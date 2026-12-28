import * as THREE from 'three';
import type { EnvState } from './timeOfDay';

const SKY_RADIUS = 5500;
const STAR_RADIUS = 5000;

const SKY_VERTEX = /* glsl */ `
  varying vec3 vDir;
  void main() {
    vDir = position;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

const SKY_FRAGMENT = /* glsl */ `
  uniform vec3 uTop;
  uniform vec3 uHorizon;
  uniform vec3 uBottom;
  uniform vec3 uSunDir;
  uniform vec3 uSunColor;
  uniform float uSunGlow;
  varying vec3 vDir;

  void main() {
    vec3 d = normalize(vDir);
    float h = d.y;
    vec3 col = h > 0.0
      ? mix(uHorizon, uTop, pow(clamp(h, 0.0, 1.0), 0.55))
      : mix(uHorizon, uBottom, pow(clamp(-h, 0.0, 1.0), 0.42));

    float sd = max(dot(d, normalize(uSunDir)), 0.0);
    col += uSunColor * (pow(sd, 260.0) * 1.8 + pow(sd, 14.0) * 0.26 * uSunGlow);

    gl_FragColor = vec4(col, 1.0);
    #include <colorspace_fragment>
  }
`;

const STAR_VERTEX = /* glsl */ `
  attribute float aPhase;
  attribute float aSize;
  uniform float uTime;
  uniform float uPixelRatio;
  varying float vAlpha;

  void main() {
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    float twinkle = 0.62 + 0.38 * sin(uTime * (0.9 + aPhase * 2.4) + aPhase * 43.0);
    vAlpha = twinkle;
    gl_PointSize = aSize * uPixelRatio;
  }
`;

const STAR_FRAGMENT = /* glsl */ `
  uniform float uOpacity;
  varying float vAlpha;

  void main() {
    float d = length(gl_PointCoord - 0.5);
    float a = smoothstep(0.5, 0.05, d);
    gl_FragColor = vec4(vec3(1.0, 0.96, 0.9), a * vAlpha * uOpacity);
    #include <colorspace_fragment>
  }
`;

/** 天空穹顶 + 夜晚闪烁星空（纯本地着色器，无任何外部贴图） */
export class SkyDome {
  readonly mesh: THREE.Mesh;
  readonly stars: THREE.Points;

  private readonly skyUniforms: {
    uTop: { value: THREE.Color };
    uHorizon: { value: THREE.Color };
    uBottom: { value: THREE.Color };
    uSunDir: { value: THREE.Vector3 };
    uSunColor: { value: THREE.Color };
    uSunGlow: { value: number };
  };

  private readonly starUniforms: {
    uTime: { value: number };
    uOpacity: { value: number };
    uPixelRatio: { value: number };
  };

  constructor() {
    this.skyUniforms = {
      uTop: { value: new THREE.Color('#27386f') },
      uHorizon: { value: new THREE.Color('#f68b4c') },
      uBottom: { value: new THREE.Color('#8b4c3b') },
      uSunDir: { value: new THREE.Vector3(0, 1, 0) },
      uSunColor: { value: new THREE.Color('#ffffff') },
      uSunGlow: { value: 1 },
    };

    const skyMaterial = new THREE.ShaderMaterial({
      uniforms: this.skyUniforms,
      vertexShader: SKY_VERTEX,
      fragmentShader: SKY_FRAGMENT,
      side: THREE.BackSide,
      depthTest: false,
      depthWrite: false,
      fog: false,
    });

    this.mesh = new THREE.Mesh(new THREE.SphereGeometry(SKY_RADIUS, 48, 24), skyMaterial);
    this.mesh.name = 'SkyDome';
    this.mesh.renderOrder = -100;
    this.mesh.frustumCulled = false;
    this.mesh.matrixAutoUpdate = true;

    this.starUniforms = {
      uTime: { value: 0 },
      uOpacity: { value: 0 },
      uPixelRatio: { value: 1 },
    };

    this.stars = new THREE.Points(buildStarGeometry(2600), new THREE.ShaderMaterial({
      uniforms: this.starUniforms,
      vertexShader: STAR_VERTEX,
      fragmentShader: STAR_FRAGMENT,
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      fog: false,
    }));
    this.stars.name = 'StarField';
    this.stars.frustumCulled = false;
    this.stars.visible = false;
  }

  update(env: EnvState, elapsed: number, cameraPosition: THREE.Vector3, pixelRatio: number): void {
    this.mesh.position.copy(cameraPosition);
    this.stars.position.copy(cameraPosition);

    this.skyUniforms.uTop.value.copy(env.skyTop);
    this.skyUniforms.uHorizon.value.copy(env.skyHorizon);
    this.skyUniforms.uBottom.value.copy(env.skyBottom);
    this.skyUniforms.uSunDir.value.copy(env.sunDir);
    this.skyUniforms.uSunColor.value.copy(env.sunColor);
    this.skyUniforms.uSunGlow.value = env.sunGlow;

    this.starUniforms.uTime.value = elapsed;
    this.starUniforms.uOpacity.value = env.starOpacity;
    this.starUniforms.uPixelRatio.value = pixelRatio;
    this.stars.visible = env.starOpacity > 0.01;
  }

  dispose(): void {
    this.mesh.geometry.dispose();
    (this.mesh.material as THREE.Material).dispose();
    this.stars.geometry.dispose();
    (this.stars.material as THREE.Material).dispose();
  }
}

function buildStarGeometry(count: number): THREE.BufferGeometry {
  const positions = new Float32Array(count * 3);
  const phases = new Float32Array(count);
  const sizes = new Float32Array(count);

  // 固定种子，保证每次打开星空一致
  let seed = 20251227;
  const rand = () => {
    seed = (seed * 1664525 + 1013904223) % 4294967296;
    return seed / 4294967296;
  };

  for (let i = 0; i < count; i += 1) {
    const u = rand();
    const v = rand();
    const theta = u * Math.PI * 2;
    // 只铺在上半球（地平线以上），避免与远景地面冲突
    const y = 0.03 + v * 0.97;
    const r = Math.sqrt(Math.max(0, 1 - y * y));
    positions[i * 3] = Math.cos(theta) * r * STAR_RADIUS;
    positions[i * 3 + 1] = y * STAR_RADIUS;
    positions[i * 3 + 2] = Math.sin(theta) * r * STAR_RADIUS;
    phases[i] = rand();
    sizes[i] = 1.2 + Math.pow(rand(), 3) * 3.2;
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geometry.setAttribute('aPhase', new THREE.BufferAttribute(phases, 1));
  geometry.setAttribute('aSize', new THREE.BufferAttribute(sizes, 1));
  return geometry;
}
