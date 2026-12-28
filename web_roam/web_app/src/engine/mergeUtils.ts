import * as THREE from 'three';

export interface MergeOptions {
  /** 每合并多少个分块材质批次让出一帧 */
  yieldEvery?: number;
  onProgress?: (done: number, total: number) => void;
}

export interface MergeResult {
  group: THREE.Group;
  meshCount: number;
  triangleCount: number;
}

const IDENTITY = new THREE.Matrix4();
const CHUNK_SIZE = 120;
const GLOBAL_SIZE = 200;

function nextFrame(): Promise<void> {
  return new Promise((resolve) => {
    if (typeof requestAnimationFrame === 'function') {
      requestAnimationFrame(() => resolve());
    } else {
      setTimeout(resolve, 0);
    }
  });
}

function mergeGeometryList(meshes: THREE.Mesh[]): THREE.BufferGeometry {
  let vertexCount = 0;
  let indexCount = 0;
  let hasUv = false;
  for (const { geometry } of meshes) {
    const position = geometry.getAttribute('position');
    vertexCount += position.count;
    indexCount += geometry.index?.count ?? position.count;
    hasUv ||= geometry.hasAttribute('uv');
  }

  const positions = new Float32Array(vertexCount * 3);
  const normals = new Float32Array(vertexCount * 3);
  const uvs = hasUv ? new Float32Array(vertexCount * 2) : null;
  const indices = vertexCount > 65535 ? new Uint32Array(indexCount) : new Uint16Array(indexCount);
  const vector = new THREE.Vector3();
  const normalMatrix = new THREE.Matrix3();

  let vertexOffset = 0;
  let indexOffset = 0;
  for (const { geometry, matrixWorld } of meshes) {
    const positionAttr = geometry.getAttribute('position');
    const index = geometry.index;
    const uv = geometry.getAttribute('uv');
    const transform = !matrixWorld.equals(IDENTITY);
    if (transform) normalMatrix.getNormalMatrix(matrixWorld);

    // 直接写入合批后的数组，共用几何体也始终从原坐标读取。
    const temporary = geometry.hasAttribute('normal') ? null : geometry.clone();
    temporary?.computeVertexNormals();
    const normalAttr = (temporary ?? geometry).getAttribute('normal');
    for (let i = 0; i < positionAttr.count; i += 1) {
      const vertex = vertexOffset + i;
      vector.fromBufferAttribute(positionAttr, i);
      if (transform) vector.applyMatrix4(matrixWorld);
      vector.toArray(positions, vertex * 3);

      vector.fromBufferAttribute(normalAttr, i);
      if (transform) vector.applyNormalMatrix(normalMatrix);
      vector.toArray(normals, vertex * 3);

      if (uv && uvs) {
        uvs[vertex * 2] = uv.getX(i);
        uvs[vertex * 2 + 1] = uv.getY(i);
      }
    }
    temporary?.dispose();

    const count = index?.count ?? positionAttr.count;
    // 镜像矩阵烘焙进顶点后，翻转索引以保留原来的正面。
    const mirrored = transform && matrixWorld.determinant() < 0;
    for (let i = 0; i < count; i += 3) {
      const a = index ? index.getX(i) : i;
      const b = index ? index.getX(i + 1) : i + 1;
      const c = index ? index.getX(i + 2) : i + 2;
      indices[indexOffset + i] = vertexOffset + a;
      indices[indexOffset + i + 1] = vertexOffset + (mirrored ? c : b);
      indices[indexOffset + i + 2] = vertexOffset + (mirrored ? b : c);
    }
    vertexOffset += positionAttr.count;
    indexOffset += count;
  }

  const merged = new THREE.BufferGeometry();
  merged.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  merged.setAttribute('normal', new THREE.BufferAttribute(normals, 3));
  if (uvs) merged.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
  merged.setIndex(new THREE.BufferAttribute(indices, 1));
  merged.computeBoundingBox();
  merged.computeBoundingSphere();
  return merged;
}

/**
 * 按世界 XZ 网格和材质合并静态网格，让渲染器独立裁剪每批网格。
 * 输入为一次性加载的分区，合批后摘除原网格并释放用完的几何体。
 */
export async function mergeStaticMeshes(
  root: THREE.Object3D,
  options: MergeOptions = {},
): Promise<MergeResult> {
  const { yieldEvery = 6, onProgress } = options;

  root.updateWorldMatrix(true, true);

  const buckets = new Map<string, { chunk: string; material: THREE.Material; meshes: THREE.Mesh[] }>();
  const geometryUses = new Map<THREE.BufferGeometry, number>();
  const retainedGeometry = new Set<THREE.BufferGeometry>();
  const skipped: THREE.Mesh[] = [];
  const worldBox = new THREE.Box3();
  const center = new THREE.Vector3();
  const size = new THREE.Vector3();

  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (!mesh.isMesh) return;
    const { geometry, material } = mesh;
    if ((mesh as THREE.SkinnedMesh).isSkinnedMesh) {
      retainedGeometry.add(geometry);
      return;
    }
    const vertexCount = geometry.getAttribute('position')?.count ?? 0;
    const count = geometry.index?.count ?? vertexCount;
    if (Array.isArray(material) || material.transparent ||
        (mesh as THREE.InstancedMesh).isInstancedMesh ||
        vertexCount === 0 || count % 3 !== 0 ||
        geometry.drawRange.start !== 0 || geometry.drawRange.count < count ||
        Object.keys(geometry.morphAttributes).length > 0 ||
        Object.keys(geometry.attributes).some((name) => name !== 'position' && name !== 'normal' && name !== 'uv')) {
      skipped.push(mesh);
      retainedGeometry.add(geometry);
      return;
    }

    if (!geometry.boundingBox) geometry.computeBoundingBox();
    worldBox.copy(geometry.boundingBox!).applyMatrix4(mesh.matrixWorld);
    worldBox.getCenter(center);
    worldBox.getSize(size);
    const chunk = size.x > GLOBAL_SIZE || size.z > GLOBAL_SIZE
      ? 'global'
      : `${Math.floor(center.x / CHUNK_SIZE)},${Math.floor(center.z / CHUNK_SIZE)}`;
    const key = `${chunk}:${material.uuid}`;

    geometryUses.set(geometry, (geometryUses.get(geometry) ?? 0) + 1);
    const bucket = buckets.get(key);
    if (bucket) {
      bucket.meshes.push(mesh);
    } else {
      buckets.set(key, { chunk, material, meshes: [mesh] });
    }
  });

  const group = new THREE.Group();
  group.name = `${root.name || 'zone'}_merged`;

  let triangleCount = 0;
  let done = 0;
  const total = buckets.size + skipped.length;

  for (const { chunk, material, meshes } of buckets.values()) {
    const merged = mergeGeometryList(meshes);
    triangleCount += merged.index!.count / 3;

    const mesh = new THREE.Mesh(merged, material);
    mesh.name = `merged · ${material.name || 'material'} · ${chunk}`;
    mesh.frustumCulled = true;
    mesh.matrixAutoUpdate = false;
    mesh.updateMatrix();
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.userData.materialName = material.name;
    group.add(mesh);

    for (const source of meshes) {
      source.removeFromParent();
      const { geometry } = source;
      const remaining = geometryUses.get(geometry)! - 1;
      if (remaining === 0) {
        geometryUses.delete(geometry);
        if (!retainedGeometry.has(geometry)) geometry.dispose();
      } else {
        geometryUses.set(geometry, remaining);
      }
    }
    meshes.length = 0;

    done += 1;
    onProgress?.(done, total);
    if (yieldEvery > 0 && done % yieldEvery === 0) {
      await nextFrame();
    }
  }

  // 保留原几何体、透明排序和世界变换（包括非均匀缩放下的嵌套变换）。
  for (const mesh of skipped) {
    mesh.matrix.copy(mesh.matrixWorld);
    mesh.matrixAutoUpdate = false;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
    triangleCount += (mesh.geometry.index?.count ?? mesh.geometry.getAttribute('position')?.count ?? 0) / 3;
    done += 1;
    onProgress?.(done, total);
  }

  return { group, meshCount: group.children.length, triangleCount };
}
