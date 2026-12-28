/** 与 public/assets/landmarks.json 对应的类型定义（只读，绝不修改该文件） */

export type TimeOfDayKey = 'morning' | 'noon' | 'sunset' | 'night';

export type PlayerMode = 'orbit' | 'walk' | 'tour';
export type QualityPreset = 'smooth' | 'balanced' | 'ultra';

export type ZoneId = 'zone_01_heritage_core' | 'zone_02_campus_modern' | 'zone_03_foliage';

export type ZoneStatus = 'idle' | 'loading' | 'ready' | 'error';

export type Vec3Tuple = [number, number, number];

export interface Landmark {
  id: string;
  name: string;
  category: string;
  zone: string;
  zone_asset: string;
  position: Vec3Tuple;
  camera_pos: Vec3Tuple;
  camera_target: Vec3Tuple;
  description: string;
}

export interface TourKeyframe {
  id: string;
  name: string;
  time: number;
  duration_hint_s: number;
  position: Vec3Tuple;
  target: Vec3Tuple;
  camera_pos: Vec3Tuple;
  camera_target: Vec3Tuple;
  description: string;
}

export interface WorldBounds {
  min: Vec3Tuple;
  max: Vec3Tuple;
  center: Vec3Tuple;
  size: Vec3Tuple;
}

export interface SpawnPoint {
  position: Vec3Tuple;
  target: Vec3Tuple;
  forward: Vec3Tuple;
  height_above_ground_m: number;
}

export interface LandmarksData {
  schema_version: string;
  world_bounds: WorldBounds;
  spawn_point: SpawnPoint;
  landmarks: Landmark[];
  tour_keyframes: TourKeyframe[];
}

/** 3D → 2D 投影后的地标标签数据（供 FloatingLabels 每帧读取） */
export interface ProjectedLandmark {
  id: string;
  x: number;
  y: number;
  distance: number;
  visible: boolean;
}

/** 玩家/相机位姿（供小地图读取） */
export interface Pose2D {
  x: number;
  y: number;
  z: number;
  yaw: number;
}
