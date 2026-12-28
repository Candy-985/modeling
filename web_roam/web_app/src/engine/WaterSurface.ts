import * as THREE from 'three';
import type { EnvState } from './timeOfDay';

const TEXTURE_SIZE = 256;
const WATER_NAME = /[水湖波溪池]/;
const SOLID_NAME = /滴水|新校 · 湖光|湖岸|松石|透水铺装|深蓝线/;

function createRippleMap(): THREE.CanvasTexture | null {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = TEXTURE_SIZE;
  const context = canvas.getContext('2d');
  if (!context) return null;

  const image = context.createImageData(TEXTURE_SIZE, TEXTURE_SIZE);
  const angleStep = 2 * Math.PI / TEXTURE_SIZE;
  for (let y = 0; y < TEXTURE_SIZE; y += 1) {
    for (let x = 0; x < TEXTURE_SIZE; x += 1) {
      // 整数频率跨过贴图边缘时相位连续，各方向叠加成缓和的水纹。
      const a = Math.cos((2 * x + 3 * y) * angleStep);
      const b = Math.cos((5 * x - 2 * y) * angleStep + 0.8);
      const c = Math.cos((7 * x + 8 * y) * angleStep + 2.1);
      const nx = -0.13 * a - 0.10 * b - 0.04 * c;
      const ny = 0.195 * a - 0.04 * b + 0.046 * c;
      const scale = 127.5 / Math.hypot(nx, ny, 1);
      const i = (y * TEXTURE_SIZE + x) * 4;
      image.data[i] = 127.5 + nx * scale;
      image.data[i + 1] = 127.5 + ny * scale;
      image.data[i + 2] = 127.5 + scale;
      image.data[i + 3] = 255;
    }
  }
  context.putImageData(image, 0, 0);

  const texture = new THREE.CanvasTexture(canvas);
  texture.name = 'Campus water ripples';
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  return texture;
}

export class WaterSurface {
  private readonly materials = new Map<THREE.MeshStandardMaterial, THREE.Texture | null>();
  private texture: THREE.CanvasTexture | null | undefined;
  private enabled = false;

  constructor(private readonly env: EnvState) {}

  register(material: THREE.Material): boolean {
    const standard = material as THREE.MeshStandardMaterial;
    if (!standard.isMeshStandardMaterial || !WATER_NAME.test(standard.name) ||
        SOLID_NAME.test(standard.name)) return false;

    if (!this.materials.has(standard)) {
      this.materials.set(standard, standard.normalMap);
      standard.roughness = 0.14;
      standard.metalness = 0.12;
      if (this.enabled) this.applyRippleMap(standard, standard.normalMap);
    }
    return true;
  }

  setEnabled(enabled: boolean): void {
    if (enabled === this.enabled) return;
    this.enabled = enabled;
    for (const [material, originalMap] of this.materials) {
      this.applyRippleMap(material, originalMap);
    }
  }

  private applyRippleMap(material: THREE.MeshStandardMaterial, originalMap: THREE.Texture | null): void {
    if (this.enabled && this.texture === undefined) this.texture = createRippleMap();
    material.normalMap = (this.enabled && this.texture) || originalMap;
    material.onBeforeCompile = this.enabled && this.texture
      ? this.addSkyReflection
      : THREE.Material.prototype.onBeforeCompile;
    material.needsUpdate = true;
  }

  private readonly addSkyReflection: THREE.MeshStandardMaterial['onBeforeCompile'] = (shader) => {
    shader.uniforms.waterSkyTop = { value: this.env.skyTop };
    shader.uniforms.waterSkyHorizon = { value: this.env.skyHorizon };
    // 湖面 GLB 没有 UV。用世界 XZ 连续采样，水纹跨分块对齐。
    shader.vertexShader = shader.vertexShader.replace('#include <uv_vertex>', `
      #include <uv_vertex>
      vec2 waterUv = (modelMatrix * vec4(position, 1.0)).xz / 18.0;
      vNormalMapUv = (normalMapTransform * vec3(waterUv, 1.0)).xy;
    `);
    shader.fragmentShader = `
      uniform vec3 waterSkyTop;
      uniform vec3 waterSkyHorizon;
    ${shader.fragmentShader}`.replace('#include <opaque_fragment>', `
      vec3 waterView = normalize(vViewPosition);
      vec3 waterReflection = reflect(-waterView, normal);
      float waterSkyHeight = clamp(dot(waterReflection, viewMatrix[1].xyz), 0.0, 1.0);
      float waterGrazing = 1.0 - clamp(dot(normal, waterView), 0.0, 1.0);
      vec3 waterSky = mix(waterSkyHorizon, waterSkyTop, smoothstep(0.0, 0.85, waterSkyHeight));
      outgoingLight = mix(outgoingLight, waterSky, 0.12 + 0.38 * waterGrazing * waterGrazing);
      #include <opaque_fragment>
    `);
  };

  update(dt: number): void {
    if (!this.enabled || !this.texture) return;
    const offset = this.texture.offset;
    offset.set((offset.x + dt * 0.021) % 1, (offset.y + dt * 0.012) % 1);
  }

  dispose(): void {
    this.texture?.dispose();
    this.materials.clear();
  }
}
