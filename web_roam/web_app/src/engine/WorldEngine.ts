import * as THREE from 'three';
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import type {
  Landmark,
  LandmarksData,
  PlayerMode,
  Pose2D,
  ProjectedLandmark,
  QualityPreset,
  TimeOfDayKey,
  ZoneId,
  ZoneStatus,
} from '../types';
import { detectMobile } from '../hooks/useIsMobile';
import { AmbientAudio } from './AmbientAudio';
import { AtmosphereParticles } from './AtmosphereParticles';
import { LandmarkBeacon } from './LandmarkBeacon';
import { NightAccents } from './NightAccents';
import { PhysicsWorld } from './PhysicsWorld';
import { PlayerController, type VirtualAction } from './PlayerController';
import { SkyDome } from './SkyDome';
import { WaterSurface } from './WaterSurface';
import { resolveAssetUrl } from './assetUrl';
import { mergeStaticMeshes } from './mergeUtils';
import {
  DEFAULT_TIME_OF_DAY,
  TIME_OF_DAY_PRESETS,
  copyEnvState,
  createEnvState,
  lerpEnvState,
  presetToState,
  type EnvState,
} from './timeOfDay';

export interface WorldEngineCallbacks {
  onProgress?: (progress: number, label: string, loadedBytes?: number, totalBytes?: number) => void;
  onReady?: () => void;
  onError?: (message: string) => void;
  onLandmarkSelect?: (landmark: Landmark) => void;
  onZoneStatus?: (zone: ZoneId, status: ZoneStatus) => void;
  onFps?: (fps: number) => void;
  onModeChange?: (mode: PlayerMode) => void;
  onTourStep?: (index: number, name: string) => void;
}

export const ZONE_ASSETS: Record<ZoneId, string> = {
  zone_01_heritage_core: resolveAssetUrl('assets/zones/zone_01_heritage_core.glb'),
  zone_02_campus_modern: resolveAssetUrl('assets/zones/zone_02_campus_modern.glb'),
  zone_03_foliage: resolveAssetUrl('assets/zones/zone_03_foliage.glb'),
};

const COLLIDER_ASSET = resolveAssetUrl('assets/colliders/campus_collider.glb');
const LANDMARKS_ASSET = resolveAssetUrl('assets/landmarks.json');
const DRACO_PATH = resolveAssetUrl('draco/');
const DOWNLOAD_SIZE_ESTIMATES: Record<string, number> = {
  [ZONE_ASSETS.zone_01_heritage_core]: 18_024_944,
  [COLLIDER_ASSET]: 592_164,
};
const LABEL_HEIGHT = 7;
const LABEL_MOVE_THRESHOLD_SQUARED = 0.03 ** 2;
const LABEL_ROTATION_THRESHOLD = Math.cos(THREE.MathUtils.degToRad(0.05) / 2);
const TAP_DISTANCE = 6;
const TAP_DURATION = 350;
const LANDMARK_PICK_RADIUS_SQUARED = 38 ** 2;
const ENV_TRANSITION_SECONDS = 2.4;
const PIXEL_RATIO_CAPS: Record<QualityPreset, number> = { smooth: 1, balanced: 1.5, ultra: 2 };

interface EmissiveEntry {
  material: THREE.MeshStandardMaterial;
  baseIntensity: number;
  hadEmissive: boolean;
  kind: 'lamp' | 'glass' | 'tail' | 'other';
}

function easeInOutCubic(t: number): number {
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

/**
 * 3D 世界引擎：渲染、分区流式加载、时空光影、玩家控制与物理步进的总装。
 * 渲染（Three.js）与物理（Rapier）通过 PhysicsWorld 解耦：物理只消费碰撞包 GLB。
 */
export class WorldEngine {
  private readonly container: HTMLElement;
  private readonly callbacks: WorldEngineCallbacks;
  /** 移动端（粗指针 / 触屏 / 窄屏 / 手机横屏）降低像素比与阴影分辨率 */
  readonly isMobile: boolean;

  private renderer!: THREE.WebGLRenderer;
  private readonly scene = new THREE.Scene();
  private camera!: THREE.PerspectiveCamera;
  private sky!: SkyDome;
  private sun!: THREE.DirectionalLight;
  private hemi!: THREE.HemisphereLight;
  private fog!: THREE.FogExp2;
  private particles: AtmosphereParticles | null = null;
  private nightAccents: NightAccents | null = null;
  private ambientAudio: AmbientAudio | null = null;
  private landmarkBeacon: LandmarkBeacon | null = null;

  private gltfLoader!: GLTFLoader;
  private dracoLoader!: DRACOLoader;

  private physics: PhysicsWorld | null = null;
  private player: PlayerController | null = null;
  private data: LandmarksData | null = null;

  private readonly envCurrent = createEnvState();
  private readonly envFrom = createEnvState();
  private readonly envTo = createEnvState();
  private readonly water = new WaterSurface(this.envCurrent);
  private envT = 1;
  private timeOfDay: TimeOfDayKey = DEFAULT_TIME_OF_DAY;

  private readonly emissiveEntries: EmissiveEntry[] = [];
  private readonly projected: ProjectedLandmark[] = [];
  private readonly lastLabelPosition = new THREE.Vector3();
  private readonly lastLabelRotation = new THREE.Quaternion();
  private readonly lastLabelProjection = new THREE.Matrix4();
  private labelViewport: DOMRectReadOnly | null = null;
  private labelProjectionDirty = true;
  private readonly tmpVector = new THREE.Vector3();
  private readonly raycaster = new THREE.Raycaster();
  private readonly pointerNdc = new THREE.Vector2();
  private readonly pickableMeshes: THREE.Mesh[] = [];
  private readonly meshZones = new WeakMap<THREE.Object3D, ZoneId>();
  private tapStart: { id: number; x: number; y: number; time: number } | null = null;

  private rafId = 0;
  private lastTime = 0;
  private elapsed = 0;
  private disposed = false;
  private ready = false;

  private fpsFrames = 0;
  private fpsTime = 0;
  private lowFpsStreak = 0;
  private highFpsStreak = 0;
  private pixelRatio = 1;
  private maxPixelRatio = 1;
  private qualityPreset: QualityPreset;

  private shadowDirty = true;
  private shadowForce = true;
  private shadowCooldown = 0;

  private resizeObserver: ResizeObserver | null = null;

  constructor(container: HTMLElement, callbacks: WorldEngineCallbacks = {}) {
    this.container = container;
    this.callbacks = callbacks;
    this.isMobile = detectMobile();
    this.qualityPreset = this.isMobile ? 'balanced' : 'ultra';
  }

  // ---------------------------------------------------------------- 初始化

  async init(): Promise<void> {
    try {
      this.setupRenderer();
      this.setupScene();
      this.setupLights();
      this.setupAtmosphere();
      this.setupLoaders();

      presetToState(TIME_OF_DAY_PRESETS[this.timeOfDay], this.envCurrent);
      copyEnvState(this.envCurrent, this.envFrom);
      copyEnvState(this.envCurrent, this.envTo);
      this.applyEnvironment();
      this.particles?.update(0, this.timeOfDay, this.getAccentTarget());

      this.callbacks.onProgress?.(0.02, '正在读取校园地标清单…');

      const progress = { landmarks: 0, zone01: 0, collider: 0 };
      let coreDownload: { loadedBytes: number; totalBytes: number } | null = null;
      const report = (label: string, loadedBytes?: number, totalBytes?: number) => {
        const value = 0.03 * progress.landmarks + 0.79 * progress.zone01 + 0.18 * progress.collider;
        const fraction = Math.max(0.02, value);
        if (coreDownload) {
          this.callbacks.onProgress?.(
            fraction, '正在加载首屏核心中轴区', coreDownload.loadedBytes, coreDownload.totalBytes,
          );
        } else {
          this.callbacks.onProgress?.(fraction, label, loadedBytes, totalBytes);
        }
      };
      const reportCollider = (fraction: number, loadedBytes: number, totalBytes: number) => {
        progress.collider = fraction * 0.9;
        report('正在加载物理碰撞包', loadedBytes, totalBytes);
      };
      const reportCore = (fraction: number, loadedBytes: number, totalBytes: number) => {
        progress.zone01 = fraction * 0.85;
        coreDownload = { loadedBytes, totalBytes };
        report('正在加载首屏核心中轴区');
      };

      let data: LandmarksData;
      let colliderRoot: THREE.Object3D;
      let zone01Root: THREE.Object3D;
      let physics: PhysicsWorld;

      if (this.isMobile) {
        // 移动端分步加载，降低 5G/Safari 并发连接与 WASM 内存峰值
        const [d, p] = await Promise.all([
          this.withRetry('读取地标清单', () => this.loadLandmarks()),
          this.withRetry('初始化物理引擎', () => PhysicsWorld.create()),
        ]);
        data = d;
        physics = p;
        progress.landmarks = 1;
        report('已读取地标清单，正在加载碰撞包…');

        colliderRoot = await this.withRetry('加载物理碰撞包', () =>
          this.loadGltf(COLLIDER_ASSET, reportCollider),
        );
        progress.collider = 1;
        report('物理碰撞包就绪，正在加载核心中轴区…');

        zone01Root = await this.withRetry('加载首屏核心中轴区', () =>
          this.loadGltf(ZONE_ASSETS.zone_01_heritage_core, reportCore),
        );
      } else {
        [data, colliderRoot, zone01Root, physics] = await Promise.all([
          this.withRetry('读取地标清单', () => this.loadLandmarks()).then((result) => {
            progress.landmarks = 1;
            report('已读取地标清单');
            return result;
          }),
          this.withRetry('加载物理碰撞包', () =>
            this.loadGltf(COLLIDER_ASSET, reportCollider),
          ).then((root) => {
            progress.collider = 1;
            report('物理碰撞包就绪');
            return root;
          }),
          this.withRetry('加载首屏核心中轴区', () =>
            this.loadGltf(ZONE_ASSETS.zone_01_heritage_core, reportCore),
          ),
          this.withRetry('初始化物理引擎', () => PhysicsWorld.create()),
        ]);
      }

      this.data = data;
      for (const { id } of data.landmarks) {
        this.projected.push({ id, x: 0, y: 0, distance: 0, visible: false });
      }
      this.physics = physics;

      this.callbacks.onProgress?.(0.9, '正在构建物理碰撞体…');
      physics.addStaticTrimeshes(colliderRoot);

      this.callbacks.onProgress?.(0.93, '正在合并首屏网格…');
      const merged = await mergeStaticMeshes(zone01Root, {
        yieldEvery: 8,
        onProgress: (done, total) => {
          this.callbacks.onProgress?.(
            0.93 + 0.06 * (done / Math.max(1, total)),
            '正在合并首屏网格…',
          );
        },
      });
      this.adoptZone(merged.group, 'zone_01_heritage_core');

      this.player = new PlayerController(this.camera, this.renderer.domElement, physics, data, {
        onModeChange: (mode) => this.callbacks.onModeChange?.(mode),
        onTourStep: (index, name) => this.callbacks.onTourStep?.(index, name),
        onFootstep: (sprint) => this.ambientAudio?.playFootstep(sprint),
      });
      this.applyInitialOrbitView();

      this.callbacks.onProgress?.(0.99, '正在预编译着色器…');
      try {
        await this.renderer.compileAsync(this.scene, this.camera);
      } catch {
        this.renderer.compile(this.scene, this.camera);
      }

      this.callbacks.onProgress?.(1, '翠亨校园已就绪');
      this.ready = true;
      this.startLoop();
      this.callbacks.onReady?.();

      void this.loadBackgroundZones();
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error);
      this.callbacks.onError?.(message);
      throw error;
    }
  }

  private setupRenderer(): void {
    this.renderer = new THREE.WebGLRenderer({
      antialias: true,
      // 拍照截图需要保留绘图缓冲
      preserveDrawingBuffer: true,
      powerPreference: 'high-performance',
    });
    this.maxPixelRatio = this.getMaxPixelRatio();
    this.pixelRatio = this.maxPixelRatio;
    this.renderer.setPixelRatio(this.pixelRatio);
    this.renderer.setSize(this.container.clientWidth || 1280, this.container.clientHeight || 720, false);
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    // 场景是静态的：阴影贴图只在光照变化 / 新分区合入时重绘
    this.renderer.shadowMap.autoUpdate = false;

    const canvas = this.renderer.domElement;
    canvas.style.width = '100%';
    canvas.style.height = '100%';
    canvas.style.display = 'block';
    this.container.appendChild(canvas);
    canvas.addEventListener('pointerdown', this.handleTapStart, { passive: true });
    canvas.addEventListener('pointermove', this.handleTapMove, { passive: true });
    canvas.addEventListener('pointerup', this.handleTapEnd, { passive: true });
    canvas.addEventListener('pointercancel', this.cancelTap);
    canvas.addEventListener('pointerleave', this.cancelTap);
    canvas.addEventListener('lostpointercapture', this.cancelTap);
  }

  private setupScene(): void {
    const width = this.container.clientWidth || 1280;
    const height = this.container.clientHeight || 720;
    this.camera = new THREE.PerspectiveCamera(55, width / height, 1, 12000);
    this.camera.position.set(0, 14, 54);

    this.fog = new THREE.FogExp2('#d9966c', 0.0012);
    this.scene.fog = this.fog;

    this.sky = new SkyDome();
    this.scene.add(this.sky.mesh);
    this.scene.add(this.sky.stars);
  }

  private setupLights(): void {
    this.hemi = new THREE.HemisphereLight('#ffffff', '#888888', 0.8);
    this.scene.add(this.hemi);

    this.sun = new THREE.DirectionalLight('#ffffff', 2);
    this.configureShadows();
    const extent = 440;
    const shadowCamera = this.sun.shadow.camera;
    shadowCamera.left = -extent;
    shadowCamera.right = extent;
    shadowCamera.top = extent;
    shadowCamera.bottom = -extent;
    shadowCamera.near = 100;
    shadowCamera.far = 1800;
    shadowCamera.updateProjectionMatrix();
    this.sun.shadow.bias = -0.0005;
    this.sun.shadow.normalBias = 0.3;
    this.scene.add(this.sun);
    this.scene.add(this.sun.target);
  }

  private setupAtmosphere(): void {
    this.nightAccents = new NightAccents();
    this.scene.add(this.nightAccents.group);

    this.ambientAudio = new AmbientAudio();
    this.ambientAudio.setTimeOfDay(this.timeOfDay);

    this.landmarkBeacon = new LandmarkBeacon();
    this.scene.add(this.landmarkBeacon.group);
    this.configureEffects();
  }

  private getMaxPixelRatio(): number {
    return Math.min(window.devicePixelRatio || 1, PIXEL_RATIO_CAPS[this.qualityPreset]);
  }

  private configureShadows(): void {
    const enabled = this.qualityPreset !== 'smooth';
    const size = this.qualityPreset === 'ultra' && !this.isMobile ? 4096 : 2048;
    const shadow = this.sun.shadow;
    this.renderer.shadowMap.enabled = enabled;
    this.sun.castShadow = enabled;
    // Three.js 会继续复用现有 RenderTarget，改尺寸时要让下一次阴影绘制重建它。
    if (shadow.map && (!enabled || shadow.mapSize.x !== size)) {
      shadow.map.dispose();
      shadow.map = null;
    }
    shadow.mapSize.set(size, size);
    if (enabled) this.requestShadowUpdate(true);
  }

  private configureEffects(): void {
    const enabled = this.qualityPreset !== 'smooth';
    this.water.setEnabled(enabled);
    if (enabled && !this.particles) {
      this.particles = new AtmosphereParticles({ isMobile: this.isMobile, pixelRatio: this.pixelRatio });
      this.particles.setCameraPosition(this.camera.position);
      this.scene.add(this.particles.points);
    }
    if (this.particles) this.particles.points.visible = enabled;
    if (this.nightAccents) {
      if (enabled) this.nightAccents.update(0, this.getAccentTarget());
      else this.nightAccents.group.visible = false;
    }
  }

  private getAccentTarget(): number {
    if (this.timeOfDay === 'night') return 1;
    if (this.timeOfDay === 'sunset') return 0.45;
    return 0;
  }

  private setupLoaders(): void {
    this.dracoLoader = new DRACOLoader();
    // 本地 Draco 解码器绝对 URL（兼容 iOS Safari Web Worker 与子路径部署）
    this.dracoLoader.setDecoderPath(DRACO_PATH);
    if (this.isMobile) {
      // 限制移动端 Worker 数量，防止 iOS Safari 内存峰值触发 Load failed
      this.dracoLoader.setWorkerLimit(1);
    }
    this.gltfLoader = new GLTFLoader();
    this.gltfLoader.setDRACOLoader(this.dracoLoader);
  }

  private async withRetry<T>(stage: string, task: () => Promise<T>, retries = 2): Promise<T> {
    let lastError: unknown;
    for (let attempt = 0; attempt <= retries; attempt++) {
      try {
        return await task();
      } catch (error) {
        lastError = error;
        if (attempt < retries) {
          await new Promise((r) => window.setTimeout(r, 600 * (attempt + 1)));
        }
      }
    }
    const detail = lastError instanceof Error ? lastError.message : String(lastError);
    throw new Error(`[${stage}] ${detail}`);
  }

  private async loadLandmarks(): Promise<LandmarksData> {
    const response = await fetch(LANDMARKS_ASSET);
    if (!response.ok) {
      throw new Error(`landmarks.json 加载失败（HTTP ${response.status}）`);
    }
    return (await response.json()) as LandmarksData;
  }

  private loadGltf(
    url: string,
    onProgress?: (fraction: number, loadedBytes: number, totalBytes: number) => void,
  ): Promise<THREE.Object3D> {
    return new Promise((resolve, reject) => {
      const estimatedBytes = DOWNLOAD_SIZE_ESTIMATES[url] ?? 0;
      let loadedBytes = 0;
      onProgress?.(0, 0, estimatedBytes);
      this.gltfLoader.load(
        url,
        (gltf) => {
          const completedBytes = loadedBytes || estimatedBytes;
          onProgress?.(1, completedBytes, completedBytes);
          resolve(gltf.scene);
        },
        (event) => {
          if (!onProgress) return;
          loadedBytes = event.loaded;
          const totalBytes = Math.max(event.total || estimatedBytes, loadedBytes);
          const fraction = totalBytes > 0 ? loadedBytes / totalBytes : 0;
          onProgress(fraction, loadedBytes, totalBytes);
        },
        (error) => reject(error instanceof Error ? error : new Error(String(error))),
      );
    });
  }

  private async loadBackgroundZones(): Promise<void> {
    const order: ZoneId[] = ['zone_02_campus_modern', 'zone_03_foliage'];
    for (const zone of order) {
      if (this.disposed) return;
      this.callbacks.onZoneStatus?.(zone, 'loading');
      try {
        const root = await this.loadGltf(ZONE_ASSETS[zone]);
        const merged = await mergeStaticMeshes(root, { yieldEvery: 8 });
        if (this.disposed) return;
        this.adoptZone(merged.group, zone, { castShadow: zone !== 'zone_03_foliage' || !this.isMobile });
        this.callbacks.onZoneStatus?.(zone, 'ready');
      } catch (error) {
        console.error(`[WorldEngine] 分区 ${zone} 加载失败`, error);
        this.callbacks.onZoneStatus?.(zone, 'error');
      }
    }
  }

  /** 把合并后的分区网格加入场景，并登记自发光材质与阴影更新 */
  private adoptZone(group: THREE.Group, zone: ZoneId, { castShadow = true }: { castShadow?: boolean } = {}): void {
    this.scene.add(group);
    group.traverse((object) => {
      if (object.matrixAutoUpdate) object.updateMatrix();
      object.matrixAutoUpdate = false;
    });
    group.updateMatrixWorld(true);

    const worldBox = new THREE.Box3();
    group.traverse((object) => {
      object.matrixWorldAutoUpdate = false;
      const mesh = object as THREE.Mesh;
      if (!mesh.isMesh) return;
      const geometry = mesh.geometry;
      if (!geometry.boundingBox) geometry.computeBoundingBox();
      const box = geometry.boundingBox;
      if (box) worldBox.copy(box).applyMatrix4(mesh.matrixWorld);
      // 6.5 km 远景背景平板不参与阴影
      if (box && worldBox.max.x - worldBox.min.x > 1500) {
        mesh.castShadow = false;
        mesh.receiveShadow = false;
      } else {
        mesh.castShadow = castShadow;
        if (zone !== 'zone_03_foliage') {
          this.pickableMeshes.push(mesh);
          this.meshZones.set(mesh, zone);
        }
      }
      let isWaterMesh = false;
      if (Array.isArray(mesh.material)) {
        for (const material of mesh.material) {
          if (this.water.register(material)) isWaterMesh = true;
        }
      } else {
        if (this.water.register(mesh.material)) isWaterMesh = true;
      }
      if (isWaterMesh) {
        // 水面关闭投射与接收阴影，彻底消除夕阳低角度法线贴图产生的斜条纹 Shadow Acne
        mesh.castShadow = false;
        mesh.receiveShadow = false;
      }
    });

    this.registerEmissiveMaterials(group);
    this.applyEmissiveBoost(this.envCurrent.emissiveBoost);
    this.requestShadowUpdate(true);
  }

  // ---------------------------------------------------------------- 画布轻点

  private readonly handleTapStart = (event: PointerEvent): void => {
    this.tapStart = null;
    if (!this.ready || !this.callbacks.onLandmarkSelect || !event.isPrimary || event.button !== 0) return;
    this.tapStart = { id: event.pointerId, x: event.clientX, y: event.clientY, time: event.timeStamp };
  };

  private readonly handleTapMove = (event: PointerEvent): void => {
    const start = this.tapStart;
    if (start?.id === event.pointerId &&
        Math.hypot(event.clientX - start.x, event.clientY - start.y) >= TAP_DISTANCE) {
      this.tapStart = null;
    }
  };

  private readonly cancelTap = (event: PointerEvent): void => {
    if (this.tapStart?.id === event.pointerId) this.tapStart = null;
  };

  private readonly handleTapEnd = (event: PointerEvent): void => {
    const start = this.tapStart;
    if (!start || start.id !== event.pointerId) return;
    this.tapStart = null;
    if (event.button !== 0 || event.timeStamp - start.time >= TAP_DURATION ||
        Math.hypot(event.clientX - start.x, event.clientY - start.y) >= TAP_DISTANCE) return;

    const landmark = this.pickLandmark(event.clientX, event.clientY);
    if (landmark) this.callbacks.onLandmarkSelect?.(landmark);
  };

  private pickLandmark(clientX: number, clientY: number): Landmark | undefined {
    if (!this.data) return;
    const rect = this.renderer.domElement.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0 ||
        clientX < rect.left || clientX >= rect.right || clientY < rect.top || clientY >= rect.bottom) return;

    this.pointerNdc.set(
      ((clientX - rect.left) / rect.width) * 2 - 1,
      1 - ((clientY - rect.top) / rect.height) * 2,
    );
    this.raycaster.setFromCamera(this.pointerNdc, this.camera);
    const hit = this.raycaster.intersectObjects(this.pickableMeshes, false)[0];
    if (!hit) return;

    const zone = this.meshZones.get(hit.object);
    let nearest: Landmark | undefined;
    let nearestDistance = LANDMARK_PICK_RADIUS_SQUARED;
    for (const landmark of this.data.landmarks) {
      const sameZone = landmark.zone === zone;
      if (!sameZone && nearest && nearest.zone === zone) continue;
      const distance = hit.point.distanceToSquared(this.tmpVector.fromArray(landmark.position));
      if (distance <= LANDMARK_PICK_RADIUS_SQUARED &&
          (!nearest || (sameZone && nearest.zone !== zone) || distance < nearestDistance)) {
        nearest = landmark;
        nearestDistance = distance;
      }
    }
    return nearest;
  }

  // ---------------------------------------------------------------- 光影

  private registerEmissiveMaterials(root: THREE.Object3D): void {
    const seen = new Set<string>();
    root.traverse((object) => {
      const mesh = object as THREE.Mesh;
      if (!mesh.isMesh) return;
      const materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
      for (const material of materials) {
        const standard = material as THREE.MeshStandardMaterial;
        if (!standard.isMeshStandardMaterial) continue;
        if (seen.has(standard.uuid)) continue;
        seen.add(standard.uuid);

        const name = standard.name || '';
        const hasEmissive =
          standard.emissive.r + standard.emissive.g + standard.emissive.b > 0.002;
        const isLamp = name.includes('灯');
        const isGlass = name.includes('玻璃');
        const isTail = name.includes('尾灯');
        if (!hasEmissive && !isLamp && !isGlass && !isTail) continue;

        this.emissiveEntries.push({
          material: standard,
          baseIntensity: standard.emissiveIntensity,
          hadEmissive: hasEmissive,
          kind: isTail ? 'tail' : isLamp ? 'lamp' : isGlass ? 'glass' : 'other',
        });
      }
    });
  }

  private applyEmissiveBoost(boost: number): void {
    for (const entry of this.emissiveEntries) {
      const { material } = entry;
      if (entry.hadEmissive) {
        material.emissiveIntensity = entry.baseIntensity * (1 + boost * 2.6);
        continue;
      }
      if (entry.kind === 'lamp') {
        material.emissive.setRGB(1.0, 0.74, 0.42);
        material.emissiveIntensity = boost * 2.2;
      } else if (entry.kind === 'tail') {
        material.emissive.setRGB(1.0, 0.12, 0.08);
        material.emissiveIntensity = boost * 1.6;
      } else {
        material.emissive.setRGB(1.0, 0.82, 0.55);
        material.emissiveIntensity = boost * 0.2;
      }
    }
  }

  private applyEnvironment(): void {
    const env = this.envCurrent;

    this.fog.color.copy(env.fogColor);
    this.fog.density = env.fogDensity;

    this.sun.color.copy(env.sunColor);
    this.sun.intensity = env.sunIntensity;

    this.hemi.color.copy(env.hemiSky);
    this.hemi.groundColor.copy(env.hemiGround);
    this.hemi.intensity = env.hemiIntensity;

    this.renderer.toneMappingExposure = env.exposure;
    this.applyEmissiveBoost(env.emissiveBoost);
    this.applySunTransform();
  }

  private applySunTransform(): void {
    const center = this.data ? this.data.world_bounds.center : [0, 0, 0];
    const target = this.sun.target.position;
    target.set(center[0], center[1], center[2]);
    this.sun.position
      .copy(target)
      .addScaledVector(this.envCurrent.sunDir, 900);
    this.sun.target.updateMatrixWorld();
    this.sun.updateMatrixWorld();
  }

  private requestShadowUpdate(force = false): void {
    this.shadowDirty = true;
    if (force) this.shadowForce = true;
  }

  private updateEnvironment(dt: number): void {
    if (this.envT >= 1) return;
    this.envT = Math.min(1, this.envT + dt / ENV_TRANSITION_SECONDS);
    lerpEnvState(this.envFrom, this.envTo, easeInOutCubic(this.envT), this.envCurrent);
    this.applyEnvironment();
    this.requestShadowUpdate(this.envT >= 1);
  }

  setTimeOfDay(key: TimeOfDayKey): void {
    if (key === this.timeOfDay && this.envT >= 1) return;
    this.timeOfDay = key;
    this.ambientAudio?.setTimeOfDay(key);
    copyEnvState(this.envCurrent, this.envFrom);
    presetToState(TIME_OF_DAY_PRESETS[key], this.envTo);
    this.envT = 0;
    this.requestShadowUpdate();
  }

  getTimeOfDay(): TimeOfDayKey {
    return this.timeOfDay;
  }

  // ---------------------------------------------------------------- 主循环

  private applyInitialOrbitView(): void {
    if (!this.player || !this.data) return;
    const spawn = this.data.spawn_point;
    const position = new THREE.Vector3(
      spawn.position[0],
      spawn.position[1] + 12,
      spawn.position[2] + 30,
    );
    const target = new THREE.Vector3(spawn.target[0], spawn.target[1], spawn.target[2] - 12);
    this.player.setOrbitView(position, target);
  }

  private startLoop(): void {
    this.lastTime = performance.now();
    this.labelViewport = this.renderer.domElement.getBoundingClientRect();
    this.resizeObserver = new ResizeObserver(() => this.handleResize());
    this.resizeObserver.observe(this.container);
    window.addEventListener('resize', this.handleResize);
    this.rafId = requestAnimationFrame(this.loop);
  }

  private readonly handleResize = (): void => {
    if (this.disposed) return;
    const width = this.container.clientWidth;
    const height = this.container.clientHeight;
    if (width <= 0 || height <= 0) return;
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(width, height, false);
    this.labelViewport = this.renderer.domElement.getBoundingClientRect();
    this.labelProjectionDirty = true;
  };

  private readonly loop = (): void => {
    if (this.disposed) return;
    this.rafId = requestAnimationFrame(this.loop);

    const now = performance.now();
    const rawDt = Math.max(0, (now - this.lastTime) / 1000);
    this.lastTime = now;
    const dt = Math.min(rawDt, 0.05);
    this.elapsed += dt;

    this.updateEnvironment(dt);

    if (this.player && this.physics) {
      this.player.update(dt);
      this.physics.step(dt);
      this.player.syncCamera();
    }

    if (this.renderer.shadowMap.enabled && this.shadowDirty) {
      this.shadowCooldown -= rawDt;
      if (this.shadowForce || this.shadowCooldown <= 0) {
        this.applySunTransform();
        this.renderer.shadowMap.needsUpdate = true;
        this.shadowDirty = false;
        this.shadowForce = false;
        this.shadowCooldown = 0.2;
      }
    }

    if (this.qualityPreset !== 'smooth') {
      const accentTarget = this.getAccentTarget();
      if (this.particles) {
        this.particles.setCameraPosition(this.camera.position);
        this.particles.setPixelRatio(this.pixelRatio);
        this.particles.update(dt, this.timeOfDay, accentTarget);
      }
      this.nightAccents?.update(dt, accentTarget);
      this.water.update(dt);
    }
    this.landmarkBeacon?.update(dt);

    this.sky.update(this.envCurrent, this.elapsed, this.camera.position, this.pixelRatio);
    this.renderer.render(this.scene, this.camera);

    this.fpsFrames += 1;
    this.fpsTime += rawDt;
    if (this.fpsTime >= 0.5) {
      const fps = this.fpsFrames / this.fpsTime;
      this.callbacks.onFps?.(Math.round(fps));
      this.adaptQuality(fps);
      this.fpsFrames = 0;
      this.fpsTime = 0;
    }
  };

  /** 每半秒采样一次。低帧约 2 秒降一级，高帧约 5 秒升一级。 */
  private adaptQuality(fps: number): void {
    this.lowFpsStreak = fps < 24 ? this.lowFpsStreak + 1 : 0;
    this.highFpsStreak = fps >= 50 ? this.highFpsStreak + 1 : 0;

    const minPixelRatio = Math.min(this.maxPixelRatio, this.isMobile ? 0.85 : 1);
    let next = this.pixelRatio;
    if (this.lowFpsStreak >= 4) {
      next = Math.max(minPixelRatio, next - 0.15);
      this.lowFpsStreak = 0;
    } else if (this.highFpsStreak >= 10) {
      next = Math.min(this.maxPixelRatio, next + 0.15);
      this.highFpsStreak = 0;
    }
    if (next !== this.pixelRatio) {
      this.pixelRatio = next;
      this.renderer.setPixelRatio(next);
    }
  }

  // ---------------------------------------------------------------- 对外接口

  getLandmarks(): Landmark[] {
    return this.data ? this.data.landmarks : [];
  }

  getData(): LandmarksData | null {
    return this.data;
  }

  isReady(): boolean {
    return this.ready;
  }

  setMode(mode: PlayerMode): void {
    this.player?.setMode(mode);
  }

  setQualityPreset(preset: QualityPreset): void {
    if (this.qualityPreset === preset || this.disposed) return;
    this.qualityPreset = preset;
    if (!this.sun) return;

    this.maxPixelRatio = this.getMaxPixelRatio();
    this.pixelRatio = this.maxPixelRatio;
    this.lowFpsStreak = this.highFpsStreak = 0;
    this.renderer.setPixelRatio(this.pixelRatio);
    this.configureShadows();
    this.configureEffects();
  }

  setSelectedLandmark(landmark: Landmark | null): void {
    if (!landmark) {
      this.landmarkBeacon?.hide();
      return;
    }
    const [x, y, z] = landmark.position;
    // 短射线从地标基点上方找地面，避开屋顶。水面地标沿用清单标高。
    const ground = landmark.category === 'lake' ? y : this.physics?.raycastGroundY(x, z, y + 0.5, 3);
    this.landmarkBeacon?.show(x, ground ?? y, z, landmark.camera_target[1] - y);
  }

  flyToLandmark(landmark: Landmark): void {
    this.player?.flyToLandmark(landmark);
  }

  walkToLandmark(landmark: Landmark): void {
    this.player?.walkToLandmark(landmark);
  }

  resetToGate(): void {
    this.player?.resetToGate();
  }

  setVirtualInput(action: VirtualAction, active: boolean): void {
    this.player?.setVirtualInput(action, active);
  }

  /** 开启 / 关闭程序化环境音（默认关闭，由用户点击按钮触发） */
  setAudioEnabled(enabled: boolean): void {
    this.ambientAudio?.setEnabled(enabled);
  }

  /** 手动敲一声翠亨钟 */
  playChime(): void {
    this.ambientAudio?.playChime();
  }

  /** 虚拟摇杆模拟量：x 右为正，y 前为正，sprint 外圈疾跑 */
  setVirtualMove(x: number, y: number, sprint: boolean): void {
    this.player?.setVirtualMove(x, y, sprint);
  }

  /** 触控跳跃 */
  triggerJump(): void {
    this.player?.triggerJump();
  }

  /** 视角回正（面向牌坊中轴） */
  resetView(): void {
    this.player?.resetView();
  }

  /** 当前玩家 / 相机位姿（小地图用） */
  getPose(): Pose2D | null {
    return this.player ? this.player.getPose() : null;
  }

  /** 高清截图：临时提升到 2x 像素比渲染一帧后导出 PNG DataURL */
  captureScreenshot(): string {
    const previous = this.pixelRatio;
    const target = Math.max(previous, 2);
    this.renderer.setPixelRatio(target);
    this.renderer.render(this.scene, this.camera);
    const dataUrl = this.renderer.domElement.toDataURL('image/png');
    this.renderer.setPixelRatio(previous);
    this.renderer.render(this.scene, this.camera);
    return dataUrl;
  }

  /** 视角和视口未明显变化时返回 null。界面配置变化时可直接读取上次结果。 */
  getProjectedLandmarks(includeCached = false): ProjectedLandmark[] | null {
    if (!this.data || !this.labelViewport) return this.projected;
    const { position, quaternion, projectionMatrix } = this.camera;
    if (!this.labelProjectionDirty &&
        position.distanceToSquared(this.lastLabelPosition) < LABEL_MOVE_THRESHOLD_SQUARED &&
        Math.abs(quaternion.dot(this.lastLabelRotation)) >= LABEL_ROTATION_THRESHOLD &&
        projectionMatrix.equals(this.lastLabelProjection)) {
      return includeCached ? this.projected : null;
    }

    const { left, top, width, height } = this.labelViewport;
    this.labelProjectionDirty = false;
    this.lastLabelPosition.copy(position);
    this.lastLabelRotation.copy(quaternion);
    this.lastLabelProjection.copy(projectionMatrix);
    this.camera.updateMatrixWorld();

    const landmarks = this.data.landmarks;
    for (let i = 0; i < landmarks.length; i += 1) {
      const item = this.projected[i];
      const anchor = landmarks[i].position;
      this.tmpVector.set(
        anchor[0],
        anchor[1] + LABEL_HEIGHT,
        anchor[2],
      );
      item.distance = position.distanceTo(this.tmpVector);
      this.tmpVector.project(this.camera);
      item.x = left + (this.tmpVector.x * 0.5 + 0.5) * width;
      item.y = top + (-this.tmpVector.y * 0.5 + 0.5) * height;
      item.visible = this.tmpVector.z > -1 && this.tmpVector.z < 1;
    }

    return this.projected;
  }

  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    this.ready = false;
    cancelAnimationFrame(this.rafId);
    window.removeEventListener('resize', this.handleResize);
    this.resizeObserver?.disconnect();

    const canvas = this.renderer.domElement;
    canvas.removeEventListener('pointerdown', this.handleTapStart);
    canvas.removeEventListener('pointermove', this.handleTapMove);
    canvas.removeEventListener('pointerup', this.handleTapEnd);
    canvas.removeEventListener('pointercancel', this.cancelTap);
    canvas.removeEventListener('pointerleave', this.cancelTap);
    canvas.removeEventListener('lostpointercapture', this.cancelTap);
    this.tapStart = null;
    this.pickableMeshes.length = 0;

    this.player?.dispose();
    this.physics?.dispose();
    this.sky.dispose();
    this.ambientAudio?.dispose();
    this.ambientAudio = null;
    this.particles?.dispose();
    this.particles = null;
    this.nightAccents?.dispose();
    this.nightAccents = null;
    this.landmarkBeacon?.dispose();
    this.landmarkBeacon = null;
    this.water.dispose();
    this.sun.dispose();
    this.dracoLoader.dispose();

    this.scene.traverse((object) => {
      const mesh = object as THREE.Mesh;
      if (!mesh.isMesh) return;
      mesh.geometry?.dispose();
      const materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
      for (const material of materials) {
        material?.dispose();
      }
    });

    this.renderer.dispose();
    canvas.remove();
  }
}
