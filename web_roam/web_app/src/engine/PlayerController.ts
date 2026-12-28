import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import type { Landmark, LandmarksData, PlayerMode, Pose2D, TourKeyframe } from '../types';
import { detectMobile } from '../hooks/useIsMobile';
import { PhysicsWorld, PLAYER_CENTER_TO_FEET } from './PhysicsWorld';

export type VirtualAction = 'forward' | 'back' | 'left' | 'right' | 'run' | 'jump';

export interface PlayerControllerCallbacks {
  onModeChange?: (mode: PlayerMode) => void;
  onTourStep?: (index: number, name: string) => void;
  onFootstep?: (sprint: boolean) => void;
}

const EYE_HEIGHT = 1.65;
const WALK_SPEED = 4.4;
const RUN_SPEED = 9.2;
const WALK_STEP_RATE = 1.85;
const RUN_STEP_RATE = 2.45;
const MIN_STEP_SPEED = 0.12;
const JUMP_SPEED = 5.4;
const GRAVITY = 18;
const TOUR_BLEND_SECONDS = 1.8;
const TOUR_HOLD_SECONDS = 3.5;
const LOOK_SENSITIVITY = 0.0032;
const TOUCH_LOOK_SENSITIVITY = 0.0042;

const MOVEMENT_CODES = new Set([
  'KeyW',
  'KeyA',
  'KeyS',
  'KeyD',
  'ArrowUp',
  'ArrowDown',
  'ArrowLeft',
  'ArrowRight',
  'Space',
]);

function easeInOutCubic(t: number): number {
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

function clamp(value: number, min: number, max: number): number {
  return Math.min(Math.max(value, min), max);
}

interface OrbitTween {
  fromPos: THREE.Vector3;
  fromTarget: THREE.Vector3;
  toPos: THREE.Vector3;
  toTarget: THREE.Vector3;
  t: number;
  duration: number;
}

interface TourState {
  phase: 'blend' | 'run' | 'hold';
  t: number;
  index: number;
  fromPos: THREE.Vector3;
  fromTarget: THREE.Vector3;
}

interface WalkPose {
  x: number;
  y: number;
  z: number;
  yaw: number;
  pitch: number;
}

/**
 * 玩家控制器：orbit（鸟瞰沙盘）/ walk（1.65m 第一人称真物理步行）/ tour（关键帧巡游）三模式无缝切换。
 */
export class PlayerController {
  private readonly camera: THREE.PerspectiveCamera;
  private readonly domElement: HTMLElement;
  private readonly physics: PhysicsWorld;
  private readonly data: LandmarksData;
  private readonly callbacks: PlayerControllerCallbacks;

  private readonly controls: OrbitControls;
  private readonly controller: ReturnType<PhysicsWorld['createCharacterController']>;
  private readonly body: ReturnType<PhysicsWorld['createPlayerBody']>['body'];
  private readonly collider: ReturnType<PhysicsWorld['createPlayerBody']>['collider'];

  private mode: PlayerMode = 'orbit';
  private yaw = 0;
  private pitch = 0;
  private velY = 0;
  private grounded = false;
  private readonly playerPos = new THREE.Vector3();
  private lastWalk: WalkPose | null = null;
  private stepPhase = 0;
  private bobOffset = 0;
  private readonly reducedMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)')?.matches ?? false;

  private readonly keys = new Set<string>();
  private readonly virtualInput: Record<VirtualAction, boolean> = {
    forward: false,
    back: false,
    left: false,
    right: false,
    run: false,
    jump: false,
  };

  /** 虚拟摇杆模拟量 + 平滑后的实际输入 */
  private virtualMove = { x: 0, y: 0, sprint: false };
  private smoothMoveX = 0;
  private smoothMoveY = 0;
  private jumpQueued = false;

  private dragging = false;
  private lookPointerId: number | null = null;
  private lastPointerX = 0;
  private lastPointerY = 0;

  private orbitTween: OrbitTween | null = null;
  private tour: TourState = {
    phase: 'blend',
    t: 0,
    index: -1,
    fromPos: new THREE.Vector3(),
    fromTarget: new THREE.Vector3(),
  };

  private readonly keyframes: TourKeyframe[];
  private readonly tourDuration: number;
  private readonly positionCurve: THREE.CatmullRomCurve3;
  private readonly targetCurve: THREE.CatmullRomCurve3;
  private readonly tmpTarget = new THREE.Vector3();
  private readonly tmpDir = new THREE.Vector3();

  constructor(
    camera: THREE.PerspectiveCamera,
    domElement: HTMLElement,
    physics: PhysicsWorld,
    data: LandmarksData,
    callbacks: PlayerControllerCallbacks = {},
  ) {
    this.camera = camera;
    this.domElement = domElement;
    this.physics = physics;
    this.data = data;
    this.callbacks = callbacks;

    this.camera.rotation.order = 'YXZ';

    this.controls = new OrbitControls(camera, domElement);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.08;
    this.controls.screenSpacePanning = false;
    this.controls.minDistance = 4;
    this.controls.maxDistance = 1300;
    this.controls.minPolarAngle = 0.05;
    // 限制俯仰角，防止相机钻到地面以下
    this.controls.maxPolarAngle = THREE.MathUtils.degToRad(86);
    // 鸟瞰移动端手势：单指旋转、双指捏合缩放 + 平移，并加大阻尼防误触
    this.controls.touches = {
      ONE: THREE.TOUCH.ROTATE,
      TWO: THREE.TOUCH.DOLLY_PAN,
    };
    if (detectMobile()) {
      this.controls.dampingFactor = 0.12;
      this.controls.rotateSpeed = 0.75;
      this.controls.zoomSpeed = 0.85;
      this.controls.panSpeed = 0.85;
    } else {
      this.controls.rotateSpeed = 0.55;
      this.controls.zoomSpeed = 0.9;
      this.controls.panSpeed = 0.9;
    }

    this.controller = physics.createCharacterController();
    const player = physics.createPlayerBody(
      data.spawn_point.position[0],
      data.spawn_point.position[1],
      data.spawn_point.position[2],
    );
    this.body = player.body;
    this.collider = player.collider;

    this.keyframes = [...data.tour_keyframes].sort((a, b) => a.time - b.time);
    this.tourDuration = this.keyframes.length > 0 ? this.keyframes[this.keyframes.length - 1].time : 0;
    this.positionCurve = new THREE.CatmullRomCurve3(
      this.keyframes.map((k) => new THREE.Vector3(...k.position)),
      false,
      'centripetal',
    );
    this.targetCurve = new THREE.CatmullRomCurve3(
      this.keyframes.map((k) => new THREE.Vector3(...k.target)),
      false,
      'centripetal',
    );

    this.respawn(false);
    this.bindEvents();
  }

  // ---------------------------------------------------------------- 公共 API

  getMode(): PlayerMode {
    return this.mode;
  }

  setMode(mode: PlayerMode): void {
    if (mode === this.mode) return;
    const previous = this.mode;
    if (previous === 'walk') {
      this.camera.position.y -= this.bobOffset;
      this.bobOffset = 0;
      this.stepPhase = 0;
    }
    this.mode = mode;
    this.orbitTween = null;
    this.dragging = false;
    this.lookPointerId = null;
    this.jumpQueued = false;

    if (mode === 'orbit') {
      this.enterOrbit(previous);
    } else if (mode === 'walk') {
      this.enterWalk();
    } else {
      this.enterTour();
    }

    this.callbacks.onModeChange?.(mode);
  }

  /** Orbit 模式平滑飞抵；Walk 模式射线定位安全地面后传送 */
  flyToLandmark(landmark: Landmark): void {
    if (this.mode === 'walk') {
      this.teleportNearLandmark(landmark);
      return;
    }
    if (this.mode === 'tour') {
      this.setMode('orbit');
    }

    const toPos = new THREE.Vector3(...landmark.camera_pos);
    const toTarget = new THREE.Vector3(...landmark.camera_target);
    const distance = this.camera.position.distanceTo(toPos);
    this.orbitTween = {
      fromPos: this.camera.position.clone(),
      fromTarget: this.controls.target.clone(),
      toPos,
      toTarget,
      t: 0,
      duration: clamp(distance / 150, 1.0, 2.8),
    };
  }

  /** 切换到步行模式并传送到地标附近 */
  walkToLandmark(landmark: Landmark): void {
    if (this.mode !== 'walk') {
      this.setMode('walk');
    }
    this.teleportNearLandmark(landmark);
  }

  /** 重置回牌坊：Orbit 飞抵牌坊机位，其余模式回到出生点步行视角 */
  resetToGate(): void {
    if (this.mode === 'orbit') {
      const gate = this.data.landmarks.find((item) => item.id === 'gate_paifang') ?? this.data.landmarks[0];
      if (gate) this.flyToLandmark(gate);
      return;
    }
    if (this.mode !== 'walk') {
      this.setMode('walk');
    }
    this.respawn(true);
  }

  /** 直接设定鸟瞰机位（初始化 / 重置视角用） */
  setOrbitView(position: THREE.Vector3, target: THREE.Vector3): void {
    this.camera.position.copy(position);
    this.controls.target.copy(target);
    this.camera.lookAt(target);
    this.controls.update();
  }

  /** 触控屏虚拟按键（旧版方向键兼容） */
  setVirtualInput(action: VirtualAction, active: boolean): void {
    this.virtualInput[action] = active;
  }

  /**
   * 虚拟摇杆模拟量（左下角 360° 摇杆调用）
   * @param x 横向偏移，右为正 [-1, 1]
   * @param y 纵向偏移，前为正 [-1, 1]
   * @param sprint 推到外圈（magnitude > 0.82）自动疾跑
   */
  setVirtualMove(x: number, y: number, sprint: boolean): void {
    this.virtualMove.x = clamp(x, -1, 1);
    this.virtualMove.y = clamp(y, -1, 1);
    this.virtualMove.sprint = sprint;
    if (x === 0 && y === 0) {
      this.smoothMoveX = 0;
      this.smoothMoveY = 0;
    }
  }

  /** 触控跳跃键：排队一次跳跃，着地后立即起跳 */
  triggerJump(): void {
    this.jumpQueued = true;
  }

  /** 视角回正：恢复面向中轴牌坊的初始朝向（不改变站立位置） */
  resetView(): void {
    const spawn = this.data.spawn_point;
    this.yaw = Math.atan2(-spawn.forward[0], -spawn.forward[2]);
    this.pitch = Math.asin(clamp(spawn.forward[1], -1, 1));
    if (this.mode === 'walk') {
      this.syncCamera();
    }
  }

  getPose(): Pose2D {
    if (this.mode === 'walk') {
      return { x: this.playerPos.x, y: this.playerPos.y, z: this.playerPos.z, yaw: this.yaw };
    }
    this.camera.getWorldDirection(this.tmpDir);
    return {
      x: this.camera.position.x,
      y: this.camera.position.y,
      z: this.camera.position.z,
      yaw: Math.atan2(-this.tmpDir.x, -this.tmpDir.z),
    };
  }

  update(dt: number): void {
    if (this.mode === 'orbit') {
      this.updateOrbit(dt);
    } else if (this.mode === 'walk') {
      this.updateWalk(dt);
    } else {
      this.updateTour(dt);
    }
  }

  /** 物理步进之后同步相机（步行模式相机跟随胶囊体） */
  syncCamera(): void {
    if (this.mode !== 'walk') return;
    const translation = this.body.translation();
    this.playerPos.set(translation.x, translation.y - PLAYER_CENTER_TO_FEET, translation.z);
    this.camera.position.set(
      translation.x,
      translation.y + (EYE_HEIGHT - PLAYER_CENTER_TO_FEET) + this.bobOffset,
      translation.z,
    );
    this.camera.rotation.set(this.pitch, this.yaw, 0, 'YXZ');

    if (this.playerPos.y < this.data.world_bounds.min[1] - 30) {
      // 兜底：万一掉出世界边界，回到出生点
      this.respawn(true);
    }
  }

  dispose(): void {
    this.unbindEvents();
    this.controls.dispose();
  }

  // ---------------------------------------------------------------- 模式进入

  private setCameraNear(near: number): void {
    if (this.camera.near === near) return;
    this.camera.near = near;
    this.camera.updateProjectionMatrix();
  }

  private enterOrbit(previous: PlayerMode): void {
    this.controls.enabled = true;
    this.setCameraNear(1);

    if (previous === 'walk' || previous === 'tour') {
      // 从当前视线无缝接管：把 Orbit 目标点放在视线前方
      this.camera.getWorldDirection(this.tmpDir);
      this.tmpTarget.copy(this.camera.position).addScaledVector(this.tmpDir, 60);
      const bounds = this.data.world_bounds;
      this.tmpTarget.x = clamp(this.tmpTarget.x, bounds.min[0], bounds.max[0]);
      this.tmpTarget.z = clamp(this.tmpTarget.z, bounds.min[2], bounds.max[2]);
      this.tmpTarget.y = clamp(this.tmpTarget.y, bounds.min[1], bounds.max[1] + 80);
      this.controls.target.copy(this.tmpTarget);
    }
    this.controls.update();
  }

  private enterWalk(): void {
    this.controls.enabled = false;
    this.setCameraNear(0.3);
    const pose = this.lastWalk;
    if (pose) {
      this.placePlayer(pose.x, pose.y, pose.z);
      this.yaw = pose.yaw;
      this.pitch = pose.pitch;
    } else {
      this.respawn(false);
    }
  }

  private enterTour(): void {
    this.controls.enabled = false;
    this.setCameraNear(0.5);
    this.camera.getWorldDirection(this.tmpDir);
    this.tour = {
      phase: 'blend',
      t: 0,
      index: -1,
      fromPos: this.camera.position.clone(),
      fromTarget: this.camera.position.clone().addScaledVector(this.tmpDir, 60),
    };
  }

  // ---------------------------------------------------------------- 每帧更新

  private updateOrbit(dt: number): void {
    const tween = this.orbitTween;
    if (tween) {
      tween.t += dt;
      const k = Math.min(1, tween.t / tween.duration);
      const e = easeInOutCubic(k);
      this.camera.position.lerpVectors(tween.fromPos, tween.toPos, e);
      this.controls.target.lerpVectors(tween.fromTarget, tween.toTarget, e);
      this.camera.lookAt(this.controls.target);
      if (k >= 1) {
        this.orbitTween = null;
        this.controls.update();
      }
    } else {
      this.controls.update();
    }

    const bounds = this.data.world_bounds;
    this.controls.target.x = clamp(this.controls.target.x, bounds.min[0], bounds.max[0]);
    this.controls.target.z = clamp(this.controls.target.z, bounds.min[2], bounds.max[2]);
    this.controls.target.y = clamp(this.controls.target.y, bounds.min[1], bounds.max[1] + 120);

    // 防止相机钻入地形
    const ground = this.physics.raycastGroundY(
      this.camera.position.x,
      this.camera.position.z,
      this.camera.position.y,
    );
    if (ground !== null && this.camera.position.y < ground + 0.8) {
      this.camera.position.y = ground + 0.8;
    }
  }

  private updateWalk(dt: number): void {
    // 虚拟摇杆模拟量平滑加减速（帧率无关），与键盘输入自然叠加
    const smooth = 1 - Math.exp(-12 * dt);
    this.smoothMoveX += (this.virtualMove.x - this.smoothMoveX) * smooth;
    this.smoothMoveY += (this.virtualMove.y - this.smoothMoveY) * smooth;

    const forward =
      (this.isActive('KeyW', 'ArrowUp', 'forward') ? 1 : 0) -
      (this.isActive('KeyS', 'ArrowDown', 'back') ? 1 : 0) +
      this.smoothMoveY;
    const strafe =
      (this.isActive('KeyD', 'ArrowRight', 'right') ? 1 : 0) -
      (this.isActive('KeyA', 'ArrowLeft', 'left') ? 1 : 0) +
      this.smoothMoveX;
    const running =
      this.keys.has('ShiftLeft') ||
      this.keys.has('ShiftRight') ||
      this.virtualInput.run ||
      this.virtualMove.sprint;
    const speed = running ? RUN_SPEED : WALK_SPEED;

    let vx = 0;
    let vz = 0;
    const magnitude = Math.hypot(forward, strafe);
    if (magnitude > 0.001) {
      const scale = Math.min(1, magnitude) / magnitude;
      const f = forward * scale;
      const s = strafe * scale;
      const sin = Math.sin(this.yaw);
      const cos = Math.cos(this.yaw);
      vx = (-sin * f + cos * s) * speed;
      vz = (-cos * f - sin * s) * speed;
    }

    const jump = this.keys.has('Space') || this.virtualInput.jump || this.jumpQueued;
    if (this.grounded) {
      if (jump) {
        this.velY = JUMP_SPEED;
        this.grounded = false;
        this.jumpQueued = false;
      } else {
        this.velY = -2;
      }
    } else {
      this.velY = Math.max(this.velY - GRAVITY * dt, -40);
    }

    const desired = { x: vx * dt, y: this.velY * dt, z: vz * dt };
    const playerHandle = this.collider.handle;
    this.controller.computeColliderMovement(
      this.collider,
      desired,
      undefined,
      undefined,
      (collider) => collider.handle !== playerHandle,
    );

    const movement = this.controller.computedMovement();
    const translation = this.body.translation();
    const next = {
      x: translation.x + movement.x,
      y: translation.y + movement.y,
      z: translation.z + movement.z,
    };
    this.body.setNextKinematicTranslation(next);
    this.grounded = this.controller.computedGrounded();
    const moved = this.grounded && this.velY <= 0 && magnitude > 0.001
      ? (movement.x * vx + movement.z * vz) / Math.hypot(vx, vz)
      : 0;
    this.updateStride(dt, moved, speed, running);

    this.lastWalk = {
      x: next.x,
      y: next.y - PLAYER_CENTER_TO_FEET,
      z: next.z,
      yaw: this.yaw,
      pitch: this.pitch,
    };
  }

  private updateStride(dt: number, moved: number, speed: number, sprint: boolean): void {
    let target = 0;
    if (dt > 0 && moved > MIN_STEP_SPEED * dt) {
      // 按移动方向统计实际位移，过滤墙面回推和横向的解穿透位移。
      const pace = Math.min(1, moved / (speed * dt));
      this.stepPhase += (sprint ? RUN_STEP_RATE : WALK_STEP_RATE) * pace * dt;
      if (this.stepPhase >= 1) {
        this.stepPhase -= 1;
        this.callbacks.onFootstep?.(sprint);
      }
      if (!this.reducedMotion) {
        const amplitude = (sprint ? 0.022 : 0.016) * pace;
        target = -Math.cos(this.stepPhase * Math.PI * 2) * amplitude;
      }
    } else {
      this.stepPhase = 0;
    }

    this.bobOffset = THREE.MathUtils.damp(this.bobOffset, target, 18, dt);
    if (target === 0 && Math.abs(this.bobOffset) < 0.0001) this.bobOffset = 0;
  }

  private updateTour(dt: number): void {
    if (this.keyframes.length < 2) return;
    const tour = this.tour;
    tour.t += dt;

    if (tour.phase === 'blend') {
      const k = Math.min(1, tour.t / TOUR_BLEND_SECONDS);
      const e = easeInOutCubic(k);
      const first = this.keyframes[0];
      this.camera.position.lerpVectors(tour.fromPos, new THREE.Vector3(...first.position), e);
      this.tmpTarget.lerpVectors(tour.fromTarget, new THREE.Vector3(...first.target), e);
      this.camera.lookAt(this.tmpTarget);
      if (k >= 1) {
        tour.phase = 'run';
        tour.t = 0;
        tour.index = -1;
      }
      return;
    }

    if (tour.phase === 'hold') {
      if (tour.t >= TOUR_HOLD_SECONDS) {
        this.camera.getWorldDirection(this.tmpDir);
        tour.phase = 'blend';
        tour.t = 0;
        tour.index = -1;
        tour.fromPos.copy(this.camera.position);
        tour.fromTarget.copy(this.camera.position).addScaledVector(this.tmpDir, 60);
      }
      return;
    }

    const count = this.keyframes.length;
    const time = Math.min(tour.t, this.tourDuration);
    let index = 0;
    while (index < count - 2 && time >= this.keyframes[index + 1].time) {
      index += 1;
    }
    const start = this.keyframes[index].time;
    const end = this.keyframes[index + 1].time;
    const weight = end > start ? (time - start) / (end - start) : 1;
    const u = clamp((index + weight) / (count - 1), 0, 1);

    this.positionCurve.getPoint(u, this.camera.position);
    this.targetCurve.getPoint(u, this.tmpTarget);
    this.camera.lookAt(this.tmpTarget);

    if (tour.index !== index) {
      tour.index = index;
      this.callbacks.onTourStep?.(index, this.keyframes[index].name);
    }

    if (tour.t >= this.tourDuration) {
      tour.phase = 'hold';
      tour.t = 0;
    }
  }

  // ---------------------------------------------------------------- 传送 / 出生

  private placePlayer(x: number, feetY: number, z: number): void {
    const centerY = feetY + PLAYER_CENTER_TO_FEET + 0.03;
    const translation = { x, y: centerY, z };
    this.body.setTranslation(translation, true);
    this.body.setNextKinematicTranslation(translation);
    this.velY = 0;
    this.grounded = false;
    this.stepPhase = 0;
    this.bobOffset = 0;
    this.playerPos.set(x, feetY, z);
  }

  private respawn(notify: boolean): void {
    const spawn = this.data.spawn_point;
    const ground = this.physics.findSafeGround(
      spawn.position[0],
      spawn.position[2],
      spawn.position[1] + 2,
    );
    const feetY = ground ? ground.y : spawn.position[1] - spawn.height_above_ground_m;
    const x = ground ? ground.x : spawn.position[0];
    const z = ground ? ground.z : spawn.position[2];
    this.placePlayer(x, feetY, z);
    this.yaw = Math.atan2(-spawn.forward[0], -spawn.forward[2]);
    this.pitch = Math.asin(clamp(spawn.forward[1], -1, 1));
    this.lastWalk = { x, y: feetY, z, yaw: this.yaw, pitch: this.pitch };
    if (notify) {
      this.syncCamera();
    }
  }

  private teleportNearLandmark(landmark: Landmark): void {
    const [cx, cy, cz] = landmark.camera_pos;
    const ground = this.physics.findSafeGround(cx, cz, cy + 0.5);
    if (!ground) return;

    this.placePlayer(ground.x, ground.y, ground.z);
    const dx = landmark.position[0] - ground.x;
    const dz = landmark.position[2] - ground.z;
    if (Math.hypot(dx, dz) > 0.5) {
      this.yaw = Math.atan2(-dx, -dz);
    }
    this.pitch = 0.06;
    this.lastWalk = {
      x: ground.x,
      y: ground.y,
      z: ground.z,
      yaw: this.yaw,
      pitch: this.pitch,
    };
    this.syncCamera();
  }

  private interruptTour(): void {
    if (this.mode !== 'tour') return;

    const camera = this.camera.position;
    const ground = this.physics.raycastGroundY(camera.x, camera.z, camera.y);
    const heightAboveGround = ground === null ? Number.POSITIVE_INFINITY : camera.y - ground;

    this.camera.getWorldDirection(this.tmpDir);
    const yaw = Math.atan2(-this.tmpDir.x, -this.tmpDir.z);
    const pitch = Math.asin(clamp(this.tmpDir.y, -1, 1));

    if (ground !== null && heightAboveGround < 3.2) {
      // 贴近地面：直接接管为步行
      this.setMode('walk');
      const safe = this.physics.findSafeGround(camera.x, camera.z, camera.y + 0.5);
      if (safe) {
        this.placePlayer(safe.x, safe.y, safe.z);
        this.yaw = yaw;
        this.pitch = pitch;
        this.lastWalk = { x: safe.x, y: safe.y, z: safe.z, yaw, pitch };
        this.syncCamera();
      }
      return;
    }

    this.setMode('orbit');
  }

  // ---------------------------------------------------------------- 输入事件

  private isActive(codeA: string, codeB: string, virtualAction: VirtualAction): boolean {
    return this.keys.has(codeA) || this.keys.has(codeB) || this.virtualInput[virtualAction];
  }

  private readonly onKeyDown = (event: KeyboardEvent): void => {
    const target = event.target as HTMLElement | null;
    if (target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA')) return;

    if (MOVEMENT_CODES.has(event.code)) {
      if (this.mode === 'tour') {
        this.interruptTour();
      }
      if (this.mode === 'walk') {
        event.preventDefault();
      }
    }
    this.keys.add(event.code);
  };

  private readonly onKeyUp = (event: KeyboardEvent): void => {
    this.keys.delete(event.code);
  };

  private readonly onBlur = (): void => {
    this.keys.clear();
    this.dragging = false;
    this.lookPointerId = null;
    this.setVirtualMove(0, 0, false);
  };

  private readonly onPointerDown = (event: PointerEvent): void => {
    if (this.mode === 'tour') {
      this.interruptTour();
      return;
    }
    if (this.mode === 'orbit') {
      this.orbitTween = null;
      return;
    }
    if (this.mode !== 'walk') return;
    if (this.lookPointerId !== null) return;

    // 触屏只接管右半屏滑动环顾：与左下角摇杆按 pointerId (touch.identifier) 完全隔离
    if (event.pointerType === 'touch' && event.clientX < window.innerWidth * 0.5) return;

    this.dragging = true;
    this.lookPointerId = event.pointerId;
    this.lastPointerX = event.clientX;
    this.lastPointerY = event.clientY;
    try {
      this.domElement.setPointerCapture(event.pointerId);
    } catch {
      // 某些环境下指针捕获可能失败，忽略即可
    }
  };

  private readonly onPointerMove = (event: PointerEvent): void => {
    if (!this.dragging || this.mode !== 'walk') return;
    if (event.pointerId !== this.lookPointerId) return;
    const dx = event.clientX - this.lastPointerX;
    const dy = event.clientY - this.lastPointerY;
    this.lastPointerX = event.clientX;
    this.lastPointerY = event.clientY;

    // 第一人称 FPS / 手游视角手感：向右滑 → 向右转，向上滑 → 向上看
    const sensitivity = event.pointerType === 'touch' ? TOUCH_LOOK_SENSITIVITY : LOOK_SENSITIVITY;
    this.yaw -= dx * sensitivity;
    this.pitch = clamp(this.pitch - dy * sensitivity, -1.45, 1.45);
  };

  private readonly onPointerUp = (event: PointerEvent): void => {
    if (event.pointerId !== this.lookPointerId) return;
    this.dragging = false;
    this.lookPointerId = null;
    try {
      if (this.domElement.hasPointerCapture(event.pointerId)) {
        this.domElement.releasePointerCapture(event.pointerId);
      }
    } catch {
      // ignore
    }
  };

  private readonly onWheel = (): void => {
    if (this.mode === 'tour') {
      this.interruptTour();
      return;
    }
    if (this.mode === 'orbit') {
      this.orbitTween = null;
    }
  };

  private bindEvents(): void {
    window.addEventListener('keydown', this.onKeyDown);
    window.addEventListener('keyup', this.onKeyUp);
    window.addEventListener('blur', this.onBlur);
    this.domElement.addEventListener('pointerdown', this.onPointerDown);
    this.domElement.addEventListener('pointermove', this.onPointerMove);
    this.domElement.addEventListener('pointerup', this.onPointerUp);
    this.domElement.addEventListener('pointercancel', this.onPointerUp);
    this.domElement.addEventListener('wheel', this.onWheel, { passive: true });
  }

  private unbindEvents(): void {
    window.removeEventListener('keydown', this.onKeyDown);
    window.removeEventListener('keyup', this.onKeyUp);
    window.removeEventListener('blur', this.onBlur);
    this.domElement.removeEventListener('pointerdown', this.onPointerDown);
    this.domElement.removeEventListener('pointermove', this.onPointerMove);
    this.domElement.removeEventListener('pointerup', this.onPointerUp);
    this.domElement.removeEventListener('pointercancel', this.onPointerUp);
    this.domElement.removeEventListener('wheel', this.onWheel);
  }
}
