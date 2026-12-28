import { Camera, Compass, Footprints, RotateCcw, Sparkles } from 'lucide-react';
import { useIsMobile } from '../hooks/useIsMobile';
import { useAppStore } from '../store/useAppStore';
import type { PlayerMode } from '../types';

const MODES: { key: PlayerMode; label: string; hint: string; icon: typeof Compass }[] = [
  { key: 'walk', label: '校园漫步', hint: '第一人称真物理步行（1.65 m 眼高）', icon: Footprints },
  { key: 'orbit', label: '鸟瞰沙盘', hint: '自由旋转 / 平移 / 缩放俯瞰全校', icon: Compass },
  { key: 'tour', label: '翠亨巡游', hint: '沿 8 个关键帧自动巡游，点击或移动即可接管', icon: Sparkles },
];

const MOBILE_MODES: { key: PlayerMode; label: string; icon: typeof Compass }[] = [
  { key: 'walk', label: '漫步', icon: Footprints },
  { key: 'orbit', label: '鸟瞰', icon: Compass },
  { key: 'tour', label: '巡游', icon: Sparkles },
];

/** 模式切换胶囊：桌面端底部居中；手机端统一沉到屏幕最底部单行胶囊，画面中上部完全留给 3D */
export function ModeSwitcher() {
  const isMobile = useIsMobile();
  const mode = useAppStore((state) => state.mode);
  const setMode = useAppStore((state) => state.setMode);
  const resetToGate = useAppStore((state) => state.resetToGate);
  const capturePhoto = useAppStore((state) => state.capturePhoto);
  const tourStep = useAppStore((state) => state.tourStep);

  if (isMobile) {
    return (
      <>
        <div
          className="pointer-events-auto fixed bottom-0 left-1/2 z-40 -translate-x-1/2"
          style={{ bottom: 'calc(env(safe-area-inset-bottom, 0px) + 8px)' }}
        >
          <div className="glass-pill flex items-center gap-0.5 whitespace-nowrap p-0.5">
            {MOBILE_MODES.map((item) => {
              const Icon = item.icon;
              const active = item.key === mode;
              return (
                <button
                  key={item.key}
                  type="button"
                  onClick={() => setMode(item.key)}
                  className={`jz-touch-none flex shrink-0 items-center gap-1 whitespace-nowrap rounded-full px-2.5 py-1 text-xs tracking-wider transition ${
                    active
                      ? 'bg-gradient-to-r from-jz-red to-jz-redlight text-jz-paper'
                      : 'text-slate-200'
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  <span>{item.label}</span>
                </button>
              );
            })}
            <span className="mx-0.5 h-3.5 w-px bg-jz-gold/30" />
            <button
              type="button"
              onClick={capturePhoto}
              className="jz-touch-none flex shrink-0 items-center gap-1 whitespace-nowrap rounded-full bg-gradient-to-r from-jz-gold to-jz-goldlight px-2.5 py-1 text-xs font-medium tracking-wider text-jz-ink"
            >
              <Camera className="h-3.5 w-3.5" />
              <span>拍照</span>
            </button>
          </div>
        </div>

        {mode === 'tour' && tourStep ? (
          <div
            className="pointer-events-none fixed left-1/2 z-30 -translate-x-1/2"
            style={{ bottom: 'calc(env(safe-area-inset-bottom, 0px) + 54px)' }}
          >
            <div className="glass-pill whitespace-nowrap px-3 py-0.5 text-[10px] tracking-widest text-jz-goldlight">
              巡游 {tourStep.index + 1}/8 · {tourStep.name}
            </div>
          </div>
        ) : null}
      </>
    );
  }

  return (
    <div className="pointer-events-none fixed inset-x-0 bottom-4 z-30 flex flex-col items-center gap-2 px-3">
      {mode === 'tour' && tourStep ? (
        <div className="glass-pill px-4 py-1.5 text-xs tracking-[0.2em] text-jz-goldlight">
          巡游 {tourStep.index + 1} / 8 · {tourStep.name}
        </div>
      ) : null}

      <div className="pointer-events-auto glass-pill flex flex-wrap items-center justify-center gap-1 p-1.5">
        {MODES.map((item) => {
          const Icon = item.icon;
          const active = item.key === mode;
          return (
            <button
              key={item.key}
              type="button"
              onClick={() => setMode(item.key)}
              title={item.hint}
              className={`flex items-center gap-1.5 rounded-full px-3.5 py-2 text-xs tracking-wider transition sm:text-sm ${
                active
                  ? 'bg-gradient-to-r from-jz-red to-jz-redlight text-jz-paper shadow-sm'
                  : 'text-slate-200 hover:bg-white/10'
              }`}
            >
              <Icon className="h-4 w-4" />
              <span>{item.label}</span>
            </button>
          );
        })}

        <span className="mx-1 hidden h-5 w-px bg-jz-gold/25 sm:inline-block" />

        <button
          type="button"
          onClick={resetToGate}
          title="回到校门牌坊"
          className="flex items-center gap-1.5 rounded-full px-3 py-2 text-xs tracking-wider text-slate-200 transition hover:bg-white/10 sm:text-sm"
        >
          <RotateCcw className="h-4 w-4 text-jz-gold" />
          <span>重置回牌坊</span>
        </button>

        <button
          type="button"
          onClick={capturePhoto}
          title="截取当前画面并合成明信片"
          className="flex items-center gap-1.5 rounded-full bg-gradient-to-r from-jz-gold to-jz-goldlight px-3.5 py-2 text-xs font-medium tracking-wider text-jz-ink transition hover:brightness-110 sm:text-sm"
        >
          <Camera className="h-4 w-4" />
          <span>明信片拍照打卡</span>
        </button>
      </div>
    </div>
  );
}
