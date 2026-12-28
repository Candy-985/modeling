import { ChevronLeft, Compass, Footprints, X } from 'lucide-react';
import { getCategoryLabel, getZoneLabel } from '../constants';
import { useIsMobile } from '../hooks/useIsMobile';
import { useAppStore } from '../store/useAppStore';

/** 右侧校史卡片（桌面）/ 底部滑出紧凑校史抽屉（手机），带「走到这里」按钮 */
export function LandmarkCard() {
  const isMobile = useIsMobile();
  const landmark = useAppStore((state) => state.selectedLandmark);
  const clearSelection = useAppStore((state) => state.clearSelection);
  const walkToLandmark = useAppStore((state) => state.walkToLandmark);
  const selectLandmark = useAppStore((state) => state.selectLandmark);
  const setMode = useAppStore((state) => state.setMode);
  const mobileSheet = useAppStore((state) => state.mobileSheet);
  const setMobileSheet = useAppStore((state) => state.setMobileSheet);

  if (!landmark) return null;

  const handleFly = () => {
    setMode('orbit');
    selectLandmark(landmark);
    if (isMobile) setMobileSheet('none');
  };

  if (isMobile) {
    if (mobileSheet !== 'detail') return null;
    return (
      <>
        <div
          className="fixed inset-0 z-[44] bg-slate-950/45"
          onClick={() => setMobileSheet('none')}
          aria-hidden="true"
        />
        <aside className="glass-panel safe-bottom fixed inset-x-0 bottom-0 z-[45] flex max-h-[55vh] flex-col rounded-t-2xl p-4">
          <div className="flex shrink-0 justify-center pb-2">
            <span className="h-1 w-10 rounded-full bg-jz-gold/45" />
          </div>

          <div className="flex shrink-0 items-start justify-between gap-2">
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <span className="rounded-full border border-jz-gold/40 bg-jz-gold/15 px-2 py-0.5 text-[10px] tracking-widest text-jz-goldlight">
                  {getCategoryLabel(landmark.category)}
                </span>
                <span className="text-[10px] tracking-widest text-slate-400">
                  {getZoneLabel(landmark.zone)}
                </span>
              </div>
              <h2 className="mt-1.5 font-serif text-base font-semibold leading-snug tracking-wide text-jz-paper">
                {landmark.name}
              </h2>
            </div>
            <button
              type="button"
              onClick={() => setMobileSheet('none')}
              className="rounded-full p-1.5 text-slate-300"
              aria-label="关闭"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          <div className="mt-2 h-px w-full shrink-0 bg-gradient-to-r from-jz-gold/50 via-jz-gold/20 to-transparent" />

          <p className="jz-scroll jz-sheet-scroll mt-2 max-h-[20vh] min-h-0 flex-1 overflow-y-auto text-xs leading-relaxed text-slate-200/95">
            {landmark.description}
          </p>

          <div className="mt-3 flex shrink-0 items-center gap-2">
            <button
              type="button"
              onClick={() => {
                walkToLandmark(landmark);
                setMobileSheet('none');
              }}
              className="flex h-10 flex-1 items-center justify-center gap-1.5 rounded-full bg-gradient-to-r from-jz-red to-jz-redlight px-3 text-xs font-medium tracking-wider text-jz-paper"
            >
              <Footprints className="h-3.5 w-3.5" />
              <span>走到这里</span>
            </button>
            <button
              type="button"
              onClick={() => setMobileSheet('landmarks')}
              className="flex h-10 items-center justify-center gap-1 rounded-full border border-jz-gold/40 px-3 text-xs tracking-wider text-jz-goldlight"
            >
              <ChevronLeft className="h-3.5 w-3.5" />
              <span>地标列表</span>
            </button>
            <button
              type="button"
              onClick={handleFly}
              className="flex h-10 items-center justify-center rounded-full border border-jz-gold/40 px-3 text-xs tracking-wider text-jz-goldlight"
              title="鸟瞰飞抵"
            >
              <Compass className="h-3.5 w-3.5" />
            </button>
          </div>
        </aside>
      </>
    );
  }

  return (
    <aside className="glass-panel fixed right-3 top-28 z-20 flex max-h-[calc(100vh-27rem)] w-72 animate-[fadeIn_0.25s_ease-out] flex-col rounded-2xl p-4 sm:right-4 sm:w-80">
      <div className="flex shrink-0 items-start justify-between gap-2">
        <div>
          <div className="flex items-center gap-2">
            <span className="rounded-full border border-jz-gold/40 bg-jz-gold/15 px-2 py-0.5 text-[10px] tracking-widest text-jz-goldlight">
              {getCategoryLabel(landmark.category)}
            </span>
            <span className="text-[10px] tracking-widest text-slate-400">
              {getZoneLabel(landmark.zone)}
            </span>
          </div>
          <h2 className="mt-2 font-serif text-lg font-semibold leading-snug tracking-wide text-jz-paper">
            {landmark.name}
          </h2>
        </div>
        <button
          type="button"
          onClick={clearSelection}
          className="rounded-full p-1 text-slate-300 transition hover:bg-white/10"
          title="关闭卡片"
        >
          <X className="h-4 w-4" />
        </button>
      </div>

      <div className="mt-3 h-px w-full shrink-0 bg-gradient-to-r from-jz-gold/50 via-jz-gold/20 to-transparent" />

      <p className="jz-scroll mt-3 min-h-0 flex-1 overflow-y-auto text-xs leading-relaxed text-slate-200/95">
        {landmark.description}
      </p>

      <div className="mt-4 flex shrink-0 items-center gap-2">
        <button
          type="button"
          onClick={() => walkToLandmark(landmark)}
          className="flex flex-1 items-center justify-center gap-1.5 rounded-full bg-gradient-to-r from-jz-red to-jz-redlight px-3 py-2 text-xs font-medium tracking-wider text-jz-paper transition hover:brightness-110"
        >
          <Footprints className="h-3.5 w-3.5" />
          <span>走到这里</span>
        </button>
        <button
          type="button"
          onClick={handleFly}
          className="flex items-center justify-center gap-1.5 rounded-full border border-jz-gold/40 px-3 py-2 text-xs tracking-wider text-jz-goldlight transition hover:bg-white/10"
          title="切换到鸟瞰沙盘并飞抵该地标"
        >
          <Compass className="h-3.5 w-3.5" />
          <span>鸟瞰</span>
        </button>
      </div>
    </aside>
  );
}
