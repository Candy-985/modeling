import * as THREE from 'three';

interface AccentLightSpec {
  position: [number, number, number];
  color: string;
  maxIntensity: number;
  distance: number;
}

/** 中轴三处暖光补光点：牌坊正门、中山广场阶梯、逸仙堂正门 */
const ACCENT_SPECS: AccentLightSpec[] = [
  { position: [0, 6.5, 4], color: '#ffb056', maxIntensity: 165, distance: 52 },
  { position: [0, 8.5, -35], color: '#ff9d4a', maxIntensity: 135, distance: 58 },
  { position: [0, 15.5, -82], color: '#ffad5c', maxIntensity: 230, distance: 68 },
];

/**
 * 华灯星夜局部暖光补光：3 盏无阴影 PointLight，随落日/夜晚系数平滑淡入淡出。
 * 白天或强度接近 0 时整组 visible = false，灯光不进入渲染光照列表，零运行时开销。
 */
export class NightAccents {
  readonly group: THREE.Group;

  private readonly lights: THREE.PointLight[] = [];
  private currentFactor = 0;
  private disposed = false;

  constructor() {
    this.group = new THREE.Group();
    this.group.name = 'NightAccents';
    this.group.visible = false;

    for (const spec of ACCENT_SPECS) {
      const light = new THREE.PointLight(spec.color, 0, spec.distance, 2);
      light.position.set(spec.position[0], spec.position[1], spec.position[2]);
      light.castShadow = false;
      light.visible = false;
      this.group.add(light);
      this.lights.push(light);
    }
  }

  update(dt: number, factor: number): void {
    if (this.disposed) return;
    const target = Math.min(Math.max(factor, 0), 1);
    const step = Math.min(Math.max(dt, 0), 0.1);
    this.currentFactor = step > 0 ? THREE.MathUtils.damp(this.currentFactor, target, 1.8, step) : target;

    if (this.currentFactor < 0.004) {
      if (this.group.visible) {
        this.group.visible = false;
        for (const light of this.lights) {
          light.intensity = 0;
          light.visible = false;
        }
      }
      return;
    }

    this.group.visible = true;
    for (let i = 0; i < this.lights.length; i += 1) {
      const light = this.lights[i];
      light.visible = true;
      light.intensity = ACCENT_SPECS[i].maxIntensity * this.currentFactor;
    }
  }

  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    for (const light of this.lights) {
      light.intensity = 0;
      light.dispose();
    }
    this.lights.length = 0;
    this.group.removeFromParent();
  }
}
