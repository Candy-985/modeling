import * as THREE from 'three';
import type { TimeOfDayKey } from '../types';

export interface TimeOfDayPreset {
  key: TimeOfDayKey;
  label: string;
  subtitle: string;
  skyTop: string;
  skyHorizon: string;
  skyBottom: string;
  sunColor: string;
  sunIntensity: number;
  /** 指向太阳的单位方向（Three.js 世界坐标，+X 东 / -Z 北） */
  sunDir: [number, number, number];
  sunGlow: number;
  hemiSky: string;
  hemiGround: string;
  hemiIntensity: number;
  fogColor: string;
  fogDensity: number;
  /** 0~1：自发光材质增强系数（落日 / 夜晚点亮灯火） */
  emissiveBoost: number;
  starOpacity: number;
  exposure: number;
}

export const TIME_OF_DAY_ORDER: TimeOfDayKey[] = ['morning', 'noon', 'sunset', 'night'];

export const TIME_OF_DAY_PRESETS: Record<TimeOfDayKey, TimeOfDayPreset> = {
  morning: {
    key: 'morning',
    label: '翠亨晨曦',
    subtitle: '晨雾初散 · 朝阳自东',
    skyTop: '#5d9bd8',
    skyHorizon: '#f6d8c0',
    skyBottom: '#dbe7f0',
    sunColor: '#ffe0ba',
    sunIntensity: 2.3,
    sunDir: [0.78, 0.4, 0.48],
    sunGlow: 1.0,
    hemiSky: '#cfe5ff',
    hemiGround: '#8c7b66',
    hemiIntensity: 0.8,
    fogColor: '#e7ddd6',
    fogDensity: 0.0015,
    emissiveBoost: 0.12,
    starOpacity: 0,
    exposure: 1.0,
  },
  noon: {
    key: 'noon',
    label: '晴空正午',
    subtitle: '碧空万里 · 日照当空',
    skyTop: '#2c7ad6',
    skyHorizon: '#bfe1ff',
    skyBottom: '#e4f1ff',
    sunColor: '#fff6e6',
    sunIntensity: 2.7,
    sunDir: [0.14, 0.93, 0.34],
    sunGlow: 0.7,
    hemiSky: '#d9ecff',
    hemiGround: '#9b917d',
    hemiIntensity: 0.8,
    fogColor: '#cfe4f7',
    fogDensity: 0.0006,
    emissiveBoost: 0,
    starOpacity: 0,
    exposure: 0.96,
  },
  sunset: {
    key: 'sunset',
    label: '南朗落日',
    subtitle: '落日西沉 · 灯火初上',
    skyTop: '#27386f',
    skyHorizon: '#f68b4c',
    skyBottom: '#8b4c3b',
    sunColor: '#ffae6b',
    sunIntensity: 2.1,
    sunDir: [-0.8, 0.2, 0.32],
    sunGlow: 1.5,
    hemiSky: '#a9a2da',
    hemiGround: '#6c4b3a',
    hemiIntensity: 0.62,
    fogColor: '#d9966c',
    fogDensity: 0.0012,
    emissiveBoost: 0.6,
    starOpacity: 0.08,
    exposure: 0.98,
  },
  night: {
    key: 'night',
    label: '华灯星夜',
    subtitle: '星垂平野 · 校园灯火',
    skyTop: '#040918',
    skyHorizon: '#18274d',
    skyBottom: '#0a0f1f',
    sunColor: '#9db9ff',
    sunIntensity: 0.75,
    sunDir: [0.42, 0.74, -0.3],
    sunGlow: 0.35,
    hemiSky: '#3d548c',
    hemiGround: '#1b2132',
    hemiIntensity: 0.85,
    fogColor: '#17223d',
    fogDensity: 0.0014,
    emissiveBoost: 1,
    starOpacity: 1,
    exposure: 1.3,
  },
};

export const DEFAULT_TIME_OF_DAY: TimeOfDayKey = 'sunset';

/** 可插值的环境状态 */
export interface EnvState {
  skyTop: THREE.Color;
  skyHorizon: THREE.Color;
  skyBottom: THREE.Color;
  sunColor: THREE.Color;
  sunIntensity: number;
  sunDir: THREE.Vector3;
  sunGlow: number;
  hemiSky: THREE.Color;
  hemiGround: THREE.Color;
  hemiIntensity: number;
  fogColor: THREE.Color;
  fogDensity: number;
  emissiveBoost: number;
  starOpacity: number;
  exposure: number;
}

export function createEnvState(): EnvState {
  return {
    skyTop: new THREE.Color(),
    skyHorizon: new THREE.Color(),
    skyBottom: new THREE.Color(),
    sunColor: new THREE.Color(),
    sunIntensity: 1,
    sunDir: new THREE.Vector3(0, 1, 0),
    sunGlow: 1,
    hemiSky: new THREE.Color(),
    hemiGround: new THREE.Color(),
    hemiIntensity: 1,
    fogColor: new THREE.Color(),
    fogDensity: 0.001,
    emissiveBoost: 0,
    starOpacity: 0,
    exposure: 1,
  };
}

export function presetToState(preset: TimeOfDayPreset, out: EnvState): EnvState {
  out.skyTop.set(preset.skyTop);
  out.skyHorizon.set(preset.skyHorizon);
  out.skyBottom.set(preset.skyBottom);
  out.sunColor.set(preset.sunColor);
  out.sunIntensity = preset.sunIntensity;
  out.sunDir.set(preset.sunDir[0], preset.sunDir[1], preset.sunDir[2]).normalize();
  out.sunGlow = preset.sunGlow;
  out.hemiSky.set(preset.hemiSky);
  out.hemiGround.set(preset.hemiGround);
  out.hemiIntensity = preset.hemiIntensity;
  out.fogColor.set(preset.fogColor);
  out.fogDensity = preset.fogDensity;
  out.emissiveBoost = preset.emissiveBoost;
  out.starOpacity = preset.starOpacity;
  out.exposure = preset.exposure;
  return out;
}

export function copyEnvState(src: EnvState, out: EnvState): EnvState {
  out.skyTop.copy(src.skyTop);
  out.skyHorizon.copy(src.skyHorizon);
  out.skyBottom.copy(src.skyBottom);
  out.sunColor.copy(src.sunColor);
  out.sunIntensity = src.sunIntensity;
  out.sunDir.copy(src.sunDir);
  out.sunGlow = src.sunGlow;
  out.hemiSky.copy(src.hemiSky);
  out.hemiGround.copy(src.hemiGround);
  out.hemiIntensity = src.hemiIntensity;
  out.fogColor.copy(src.fogColor);
  out.fogDensity = src.fogDensity;
  out.emissiveBoost = src.emissiveBoost;
  out.starOpacity = src.starOpacity;
  out.exposure = src.exposure;
  return out;
}

export function lerpEnvState(a: EnvState, b: EnvState, t: number, out: EnvState): EnvState {
  out.skyTop.copy(a.skyTop).lerp(b.skyTop, t);
  out.skyHorizon.copy(a.skyHorizon).lerp(b.skyHorizon, t);
  out.skyBottom.copy(a.skyBottom).lerp(b.skyBottom, t);
  out.sunColor.copy(a.sunColor).lerp(b.sunColor, t);
  out.sunIntensity = THREE.MathUtils.lerp(a.sunIntensity, b.sunIntensity, t);
  out.sunDir.copy(a.sunDir).lerp(b.sunDir, t).normalize();
  out.sunGlow = THREE.MathUtils.lerp(a.sunGlow, b.sunGlow, t);
  out.hemiSky.copy(a.hemiSky).lerp(b.hemiSky, t);
  out.hemiGround.copy(a.hemiGround).lerp(b.hemiGround, t);
  out.hemiIntensity = THREE.MathUtils.lerp(a.hemiIntensity, b.hemiIntensity, t);
  out.fogColor.copy(a.fogColor).lerp(b.fogColor, t);
  out.fogDensity = THREE.MathUtils.lerp(a.fogDensity, b.fogDensity, t);
  out.emissiveBoost = THREE.MathUtils.lerp(a.emissiveBoost, b.emissiveBoost, t);
  out.starOpacity = THREE.MathUtils.lerp(a.starOpacity, b.starOpacity, t);
  out.exposure = THREE.MathUtils.lerp(a.exposure, b.exposure, t);
  return out;
}
