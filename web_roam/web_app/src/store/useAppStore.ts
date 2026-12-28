import { create } from 'zustand';
import type { WorldEngine } from '../engine/WorldEngine';
import { detectMobile } from '../hooks/useIsMobile';
import type {
  Landmark,
  PlayerMode,
  QualityPreset,
  TimeOfDayKey,
  WorldBounds,
  ZoneId,
  ZoneStatus,
} from '../types';

export type AppPhase = 'loading' | 'ready' | 'error';

interface AppState {
  phase: AppPhase;
  progress: number;
  loadLabel: string;
  loadedBytes: number;
  totalBytes: number;
  errorMessage: string | null;

  landmarks: Landmark[];
  worldBounds: WorldBounds | null;

  mode: PlayerMode;
  timeOfDay: TimeOfDayKey;
  qualityPreset: QualityPreset;
  showLabels: boolean;
  audioEnabled: boolean;
  fps: number;
  zoneStatus: Record<ZoneId, ZoneStatus>;
  selectedLandmark: Landmark | null;
  tourStep: { index: number; name: string } | null;
  photoDataUrl: string | null;
  toast: string | null;

  /** 手机端 Bottom Sheet 抽屉状态与悬浮小地图开关 */
  mobileSheet: 'none' | 'landmarks' | 'detail';
  showMobileMap: boolean;

  /** 引擎实例（非响应式数据，仅用于派发动作） */
  engine: WorldEngine | null;

  setEngine: (engine: WorldEngine | null) => void;
  setProgress: (progress: number, label: string, loadedBytes?: number, totalBytes?: number) => void;
  setReady: () => void;
  setError: (message: string) => void;
  setLandmarks: (landmarks: Landmark[], bounds: WorldBounds) => void;
  setMode: (mode: PlayerMode) => void;
  applyModeFromEngine: (mode: PlayerMode) => void;
  setTimeOfDay: (key: TimeOfDayKey) => void;
  setQualityPreset: (preset: QualityPreset) => void;
  toggleLabels: () => void;
  toggleAudio: () => void;
  setFps: (fps: number) => void;
  setZoneStatus: (zone: ZoneId, status: ZoneStatus) => void;
  selectLandmark: (landmark: Landmark, options?: { fly?: boolean }) => void;
  clearSelection: () => void;
  walkToLandmark: (landmark: Landmark) => void;
  resetToGate: () => void;
  capturePhoto: () => void;
  closePhoto: () => void;
  setTourStep: (index: number, name: string) => void;
  showToast: (message: string) => void;
  clearToast: () => void;
  setMobileSheet: (sheet: 'none' | 'landmarks' | 'detail') => void;
  toggleMobileMap: () => void;
}

export const useAppStore = create<AppState>((set, get) => ({
  phase: 'loading',
  progress: 0,
  loadLabel: '正在唤醒翠亨校园…',
  loadedBytes: 0,
  totalBytes: 0,
  errorMessage: null,

  landmarks: [],
  worldBounds: null,

  mode: 'orbit',
  timeOfDay: 'sunset',
  qualityPreset: detectMobile() ? 'balanced' : 'ultra',
  showLabels: true,
  audioEnabled: false,
  fps: 0,
  zoneStatus: {
    zone_01_heritage_core: 'loading',
    zone_02_campus_modern: 'idle',
    zone_03_foliage: 'idle',
  },
  selectedLandmark: null,
  tourStep: null,
  photoDataUrl: null,
  toast: null,

  mobileSheet: 'none',
  showMobileMap: false,

  engine: null,

  setEngine: (engine) => set({ engine }),

  setProgress: (progress, label, loadedBytes = 0, totalBytes = 0) =>
    set({ progress, loadLabel: label, loadedBytes, totalBytes }),

  setReady: () => set({ phase: 'ready', progress: 100 }),

  setError: (message) => set({ phase: 'error', errorMessage: message }),

  setLandmarks: (landmarks, bounds) => set({ landmarks, worldBounds: bounds }),

  setMode: (mode) => {
    set({ mode, tourStep: mode === 'tour' ? get().tourStep : null });
    get().engine?.setMode(mode);
  },

  applyModeFromEngine: (mode) => set({ mode }),

  setTimeOfDay: (key) => {
    set({ timeOfDay: key });
    get().engine?.setTimeOfDay(key);
  },

  setQualityPreset: (preset) => {
    set({ qualityPreset: preset });
    get().engine?.setQualityPreset(preset);
  },

  toggleLabels: () => set((state) => ({ showLabels: !state.showLabels })),

  toggleAudio: () => {
    const next = !get().audioEnabled;
    set({ audioEnabled: next });
    // 在点击事件同步链中直接触发，兼容 iOS Safari AudioContext 自动播放解锁策略
    get().engine?.setAudioEnabled(next);
  },

  setFps: (fps) => set({ fps }),

  setZoneStatus: (zone, status) =>
    set((state) => ({ zoneStatus: { ...state.zoneStatus, [zone]: status } })),

  selectLandmark: (landmark, { fly = true } = {}) => {
    set({ selectedLandmark: landmark });
    if (fly) get().engine?.flyToLandmark(landmark);
  },

  clearSelection: () => set((state) => ({
    selectedLandmark: null,
    mobileSheet: state.mobileSheet === 'detail' ? 'none' : state.mobileSheet,
  })),

  walkToLandmark: (landmark) => {
    set({ selectedLandmark: landmark });
    get().engine?.walkToLandmark(landmark);
  },

  resetToGate: () => {
    get().clearSelection();
    get().engine?.resetToGate();
  },

  capturePhoto: () => {
    const engine = get().engine;
    if (!engine) return;
    try {
      const dataUrl = engine.captureScreenshot();
      set({ photoDataUrl: dataUrl });
    } catch (error) {
      console.error('[App] 截图失败', error);
      set({ toast: '拍照失败，请稍后重试' });
    }
  },

  closePhoto: () => set({ photoDataUrl: null }),

  setTourStep: (index, name) => set({ tourStep: { index, name } }),

  showToast: (message) => set({ toast: message }),

  clearToast: () => set({ toast: null }),

  setMobileSheet: (sheet) => set((state) => ({
    mobileSheet: sheet,
    selectedLandmark: state.mobileSheet === 'detail' && sheet !== 'detail' ? null : state.selectedLandmark,
  })),

  toggleMobileMap: () => set((state) => ({ showMobileMap: !state.showMobileMap })),
}));
