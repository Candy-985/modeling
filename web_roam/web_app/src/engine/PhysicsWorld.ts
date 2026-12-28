import RAPIER from '@dimforge/rapier3d-compat';
import type {
  Collider,
  KinematicCharacterController,
  RigidBody,
  World,
} from '@dimforge/rapier3d-compat';
import * as THREE from 'three';

export interface SafeGround {
  x: number;
  y: number;
  z: number;
}

export interface PlayerBody {
  body: RigidBody;
  collider: Collider;
}

/** 角色胶囊参数：总高 1.7 m，配合 1.65 m 眼高 */
export const PLAYER_CAPSULE_RADIUS = 0.3;
export const PLAYER_CAPSULE_HALF_HEIGHT = 0.55;
/** 胶囊中心到脚底的距离 */
export const PLAYER_CENTER_TO_FEET = PLAYER_CAPSULE_HALF_HEIGHT + PLAYER_CAPSULE_RADIUS;

/**
 * 物理世界：只把 colliders/campus_collider.glb 的网格提取为静态 Trimesh，
 * 三个渲染 GLB 绝不进入物理引擎（渲染与物理彻底解耦）。
 */
export class PhysicsWorld {
  readonly world: World;

  private readonly groundBody: RigidBody;
  private readonly colliderNames = new Map<number, string>();
  private playerCollider: Collider | null = null;
  private disposed = false;

  static async create(): Promise<PhysicsWorld> {
    await RAPIER.init();
    return new PhysicsWorld();
  }

  private constructor() {
    this.world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    this.groundBody = this.world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
  }

  /** 遍历碰撞包所有 Mesh（应用完整世界矩阵）创建静态 Trimesh 碰撞体 */
  addStaticTrimeshes(root: THREE.Object3D): { colliders: number; triangles: number } {
    root.updateMatrixWorld(true);

    let colliders = 0;
    let triangles = 0;
    const vertex = new THREE.Vector3();

    root.traverse((object) => {
      const mesh = object as THREE.Mesh;
      if (!mesh.isMesh) return;

      const geometry = mesh.geometry;
      const position = geometry.getAttribute('position');
      if (!position) return;

      const vertices = new Float32Array(position.count * 3);
      const isIdentity = mesh.matrixWorld.equals(new THREE.Matrix4());
      for (let i = 0; i < position.count; i += 1) {
        if (isIdentity) {
          vertices[i * 3] = position.getX(i);
          vertices[i * 3 + 1] = position.getY(i);
          vertices[i * 3 + 2] = position.getZ(i);
        } else {
          vertex.set(position.getX(i), position.getY(i), position.getZ(i)).applyMatrix4(mesh.matrixWorld);
          vertices[i * 3] = vertex.x;
          vertices[i * 3 + 1] = vertex.y;
          vertices[i * 3 + 2] = vertex.z;
        }
      }

      let indices: Uint32Array;
      if (geometry.index) {
        const source = geometry.index.array;
        indices = new Uint32Array(source.length);
        for (let i = 0; i < source.length; i += 1) indices[i] = source[i];
      } else {
        indices = new Uint32Array(position.count);
        for (let i = 0; i < position.count; i += 1) indices[i] = i;
      }

      const desc = RAPIER.ColliderDesc.trimesh(vertices, indices);
      const collider = this.world.createCollider(desc, this.groundBody);
      this.colliderNames.set(collider.handle, mesh.name || `collider_${colliders}`);
      colliders += 1;
      triangles += indices.length / 3;
    });

    // 查询管线在 step 中更新，创建碰撞体后先推进一次，保证射线立即可用
    this.world.step();

    return { colliders, triangles };
  }

  /** 创建步行角色控制器：自动上台阶 + 贴地吸附 */
  createCharacterController(): KinematicCharacterController {
    const controller = this.world.createCharacterController(0.02);
    controller.setUp({ x: 0, y: 1, z: 0 });
    controller.enableAutostep(0.32, 0.15, true);
    controller.enableSnapToGround(0.4);
    controller.setMaxSlopeClimbAngle(THREE.MathUtils.degToRad(50));
    controller.setMinSlopeSlideAngle(THREE.MathUtils.degToRad(38));
    controller.setApplyImpulsesToDynamicBodies(false);
    controller.setSlideEnabled(true);
    return controller;
  }

  /** 创建运动学玩家胶囊体 */
  createPlayerBody(x: number, y: number, z: number): PlayerBody {
    const bodyDesc = RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation(x, y, z);
    const body = this.world.createRigidBody(bodyDesc);
    const colliderDesc = RAPIER.ColliderDesc.capsule(
      PLAYER_CAPSULE_HALF_HEIGHT,
      PLAYER_CAPSULE_RADIUS,
    );
    const collider = this.world.createCollider(colliderDesc, body);
    this.playerCollider = collider;
    this.world.step();
    return { body, collider };
  }

  /**
   * 安全地面高度查询：从 (x, startY, z) 向下投射射线，返回地面 Y。
   * 未命中返回 null（调用方必须回退到安全高度，避免传送时掉到地底）。
   */
  raycastGroundY(x: number, z: number, startY: number, maxDistance = 600): number | null {
    const ray = new RAPIER.Ray({ x, y: startY, z }, { x: 0, y: -1, z: 0 });
    const hit = this.world.castRay(
      ray,
      maxDistance,
      true,
      undefined,
      undefined,
      this.playerCollider ?? undefined,
    );
    if (!hit) return null;
    return startY - hit.timeOfImpact;
  }

  /** 头顶净空检查：角色站立所需高度内是否被遮挡 */
  hasHeadroom(x: number, y: number, z: number, height = 1.75): boolean {
    const ray = new RAPIER.Ray({ x, y: y + 0.3, z }, { x: 0, y: 1, z: 0 });
    const hit = this.world.castRay(
      ray,
      Math.max(0.1, height - 0.3),
      true,
      undefined,
      undefined,
      this.playerCollider ?? undefined,
    );
    return hit === null;
  }

  /** 在 (x, z) 附近寻找可站立的安全地面（先正下方，再向外环形扩散） */
  findSafeGround(x: number, z: number, startY: number, height = 1.75): SafeGround | null {
    const direct = this.raycastGroundY(x, z, startY);
    if (direct !== null && this.hasHeadroom(x, direct, z, height)) {
      return { x, y: direct, z };
    }

    const radii = [1.5, 3, 5, 8, 12, 18];
    for (const radius of radii) {
      for (let i = 0; i < 8; i += 1) {
        const angle = (i / 8) * Math.PI * 2;
        const px = x + Math.cos(angle) * radius;
        const pz = z + Math.sin(angle) * radius;
        const ground = this.raycastGroundY(px, pz, startY);
        if (ground === null) continue;
        if (!this.hasHeadroom(px, ground, pz, height)) continue;
        return { x: px, y: ground, z: pz };
      }
    }

    return null;
  }

  getColliderName(handle: number): string | undefined {
    return this.colliderNames.get(handle);
  }

  step(dt: number): void {
    if (this.disposed) return;
    this.world.timestep = Math.min(Math.max(dt, 1 / 240), 1 / 20);
    this.world.step();
  }

  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    this.world.free();
  }
}
