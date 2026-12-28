import * as THREE from 'three';
import type { TimeOfDayKey } from '../types';

const DESKTOP_COUNT = 260;
const MOBILE_COUNT = 120;

const VERTEX_SHADER = /* glsl */ `
uniform float uTime;
uniform float uNightFactor;
uniform float uPixelRatio;
uniform vec3 uCameraCenter;

attribute vec4 aSeed;

varying float vNightFactor;
varying float vColorMix;
varying float vAlpha;
varying float vAngle;
varying float vTwinkle;

void main() {
  float phase = aSeed.x * 6.2831853;
  float t = uTime;

  // 约 32% 粒子环绕相机周边，其余散布在中轴核心区 X∈[-55,55], Z∈[-110,45]
  float followMask = step(0.68, aSeed.w);
  vec2 regionCenter = mix(vec2(0.0, -32.5), uCameraCenter.xz, followMask);
  vec2 halfExtent = mix(vec2(55.0, 77.5), vec2(26.0, 26.0), followMask);
  float spanX = halfExtent.x * 2.0;
  float spanZ = halfExtent.y * 2.0;

  // 花瓣：翠亨微风斜向吹拂、缓缓翻转飘落（首尾平滑淡入淡出）
  float fallCycle = 33.0;
  float fallOffset = mod(t * (0.95 + aSeed.y * 0.85) + position.y * fallCycle, fallCycle);
  float petalY = 34.0 - fallOffset;
  float petalX = mod(position.x * spanX + fallOffset * 0.48 + sin(t * 0.7 + phase) * 2.6, spanX) - halfExtent.x;
  float petalZ = mod(position.z * spanZ - fallOffset * 0.16 + cos(t * 0.55 + phase * 1.3) * 2.2 + spanZ * 10.0, spanZ) - halfExtent.y;
  vec3 petalPos = vec3(
    regionCenter.x + petalX + sin(t * 2.1 + phase * 2.0) * 0.45,
    petalY + sin(t * 2.6 + phase) * 0.18,
    regionCenter.y + petalZ
  );
  float petalAlpha = smoothstep(1.2, 5.5, petalY) * (1.0 - smoothstep(28.0, 34.0, petalY));

  // 流萤：草坪与湖面上空低缓盘旋起伏
  vec3 fireflyPos = vec3(
    regionCenter.x + (position.x - 0.5) * spanX + sin(t * (0.32 + aSeed.y * 0.3) + phase) * 3.2,
    1.8 + position.y * 9.0 + sin(t * 0.85 + phase * 1.7) * 1.15,
    regionCenter.y + (position.z - 0.5) * spanZ + cos(t * (0.28 + aSeed.y * 0.25) + phase) * 3.2
  );
  float twinkleWave = 0.5 + 0.5 * sin(t * (1.8 + aSeed.y * 2.2) + phase * 3.0);
  float twinkle = 0.22 + 0.78 * pow(twinkleWave, 2.2);

  vec3 worldPos = mix(petalPos, fireflyPos, uNightFactor);
  vec4 mvPosition = modelViewMatrix * vec4(worldPos, 1.0);

  float baseSize = mix(1.45 + aSeed.z * 1.05, 2.6 + aSeed.z * 1.6, uNightFactor);
  gl_PointSize = clamp(baseSize * uPixelRatio * (240.0 / max(2.0, -mvPosition.z)), 1.0, 80.0 * uPixelRatio);
  gl_Position = projectionMatrix * mvPosition;

  float distanceFade = 1.0 - smoothstep(110.0, 210.0, -mvPosition.z);
  vNightFactor = uNightFactor;
  vColorMix = aSeed.y;
  vAlpha = mix(petalAlpha, twinkle, uNightFactor) * distanceFade;
  vAngle = phase + t * (0.6 + aSeed.z * 0.8);
  vTwinkle = twinkle;
}
`;

const FRAGMENT_SHADER = /* glsl */ `
varying float vNightFactor;
varying float vColorMix;
varying float vAlpha;
varying float vAngle;
varying float vTwinkle;

void main() {
  if (vAlpha <= 0.003) discard;
  vec2 uv = gl_PointCoord - vec2(0.5);
  float d = length(uv) * 2.0;

  // 凤凰木花瓣：带弧度的椭圆花瓣，橙红至金粉渐变
  float s = sin(vAngle);
  float c = cos(vAngle);
  vec2 ruv = vec2(c * uv.x - s * uv.y, s * uv.x + c * uv.y);
  vec2 petalUv = ruv * vec2(2.1, 3.3);
  float petalMask = smoothstep(1.0, 0.42, length(petalUv));
  vec3 petalColor = mix(vec3(1.0, 0.27, 0.14), vec3(1.0, 0.66, 0.34), smoothstep(0.0, 0.7, vColorMix));
  petalColor = mix(petalColor, vec3(1.0, 0.44, 0.55), smoothstep(0.75, 1.0, vColorMix) * 0.65);
  petalColor *= 0.85 + 0.25 * smoothstep(0.4, -0.3, ruv.x * 4.0);
  float petalAlpha = petalMask * vAlpha * 0.9;

  // 流萤：暖黄至浅绿柔和光晕，中心亮核
  vec3 fireflyColor = mix(vec3(1.0, 0.85, 0.36), vec3(0.76, 1.0, 0.5), smoothstep(0.35, 0.85, vColorMix));
  float halo = exp(-d * d * 4.8);
  float core = exp(-d * d * 36.0);
  vec3 fireflyRgb = fireflyColor * (0.75 + core * 1.8);
  float fireflyAlpha = clamp(halo * 0.85 + core * 0.6, 0.0, 1.0) * vAlpha;

  vec3 color = mix(petalColor, fireflyRgb, vNightFactor);
  float alpha = mix(petalAlpha, fireflyAlpha, vNightFactor);
  if (alpha <= 0.003) discard;
  gl_FragColor = vec4(color, alpha);
}
`;

export interface AtmosphereParticlesOptions {
  isMobile?: boolean;
  pixelRatio?: number;
}

/**
 * 翠亨氛围粒子：单个 THREE.Points + 自定义 Shader 驱动运动与形态过渡。
 * CPU 每帧只更新 uniform 与阻尼系数，零数组重写、零 GC 分配。
 */
export class AtmosphereParticles {
  readonly points: THREE.Points;

  private readonly geometry: THREE.BufferGeometry;
  private readonly material: THREE.ShaderMaterial;
  private readonly uniforms: {
    uTime: { value: number };
    uNightFactor: { value: number };
    uPixelRatio: { value: number };
    uCameraCenter: { value: THREE.Vector3 };
  };

  private elapsed = 0;
  private nightMix = 0;
  private additive = false;
  private disposed = false;

  constructor(options: AtmosphereParticlesOptions = {}) {
    const count = options.isMobile ? MOBILE_COUNT : DESKTOP_COUNT;
    const positions = new Float32Array(count * 3);
    const seeds = new Float32Array(count * 4);

    for (let i = 0; i < count; i += 1) {
      const i3 = i * 3;
      positions[i3] = Math.random();
      positions[i3 + 1] = Math.random();
      positions[i3 + 2] = Math.random();

      const i4 = i * 4;
      seeds[i4] = Math.random();
      seeds[i4 + 1] = Math.random();
      seeds[i4 + 2] = Math.random();
      seeds[i4 + 3] = Math.random();
    }

    this.geometry = new THREE.BufferGeometry();
    this.geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    this.geometry.setAttribute('aSeed', new THREE.BufferAttribute(seeds, 4));
    this.geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 16, -32), 260);

    this.uniforms = {
      uTime: { value: 0 },
      uNightFactor: { value: 0 },
      uPixelRatio: { value: options.pixelRatio ?? 1 },
      uCameraCenter: { value: new THREE.Vector3(0, 8, 0) },
    };

    this.material = new THREE.ShaderMaterial({
      uniforms: this.uniforms,
      vertexShader: VERTEX_SHADER,
      fragmentShader: FRAGMENT_SHADER,
      transparent: true,
      depthWrite: false,
      blending: THREE.NormalBlending,
    });

    this.points = new THREE.Points(this.geometry, this.material);
    this.points.frustumCulled = false;
    this.points.renderOrder = 2;
  }

  /** 同步相机位置，让部分粒子环绕在漫游/步行视野周边（复用 Vector3，零分配） */
  setCameraPosition(position: THREE.Vector3): void {
    this.uniforms.uCameraCenter.value.copy(position);
  }

  setPixelRatio(pixelRatio: number): void {
    this.uniforms.uPixelRatio.value = pixelRatio;
  }

  update(dt: number, timeOfDay: TimeOfDayKey, nightFactor: number): void {
    if (this.disposed) return;
    const step = Math.min(Math.max(dt, 0), 0.1);
    this.elapsed += step;

    const clampedNight = Math.min(Math.max(nightFactor, 0), 1);
    const targetNight = timeOfDay === 'night' ? Math.max(0.8, clampedNight) : clampedNight * 0.12;
    this.nightMix = THREE.MathUtils.damp(this.nightMix, targetNight, 1.7, step);

    this.uniforms.uTime.value = this.elapsed;
    this.uniforms.uNightFactor.value = this.nightMix;

    // 白天花瓣用普通透明混合保证清晰，星夜流萤切换加法光晕；仅跨界时切换一次
    const useAdditive = this.nightMix > 0.5;
    if (useAdditive !== this.additive) {
      this.additive = useAdditive;
      this.material.blending = useAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
    }
  }

  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    this.points.removeFromParent();
    this.geometry.dispose();
    this.material.dispose();
  }
}
