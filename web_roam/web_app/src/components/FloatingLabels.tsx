import { useEffect, useRef } from 'react';
import { useIsMobile } from '../hooks/useIsMobile';
import { useAppStore } from '../store/useAppStore';
import type { PlayerMode } from '../types';

const UPDATE_INTERVAL_MS = 60;

/** 不同模式下的标签淡出距离（米）：[完全可见上限, 完全淡出下限] */
const FADE_RANGE: Record<PlayerMode, [number, number]> = {
  walk: [140, 460],
  tour: [280, 900],
  orbit: [620, 1800],
};

interface LabelBounds {
  left: number;
  right: number;
  top: number;
  bottom: number;
}

/** 优先保留选中和较近的地标，避免投影后的标签互相遮挡。 */
export function FloatingLabels() {
  const isMobile = useIsMobile();
  const landmarks = useAppStore((state) => state.landmarks);
  const showLabels = useAppStore((state) => state.showLabels);
  const engine = useAppStore((state) => state.engine);
  const mode = useAppStore((state) => state.mode);
  const selectedId = useAppStore((state) => state.selectedLandmark?.id ?? null);
  const refs = useRef<(HTMLButtonElement | null)[]>([]);

  useEffect(() => {
    if (!engine || !showLabels) return;

    const [fullDistance, fadeDistance] = FADE_RANGE[mode];
    const maxLabels = isMobile ? 5 : 12;
    const halfGap = (isMobile ? 12 : 10) / 2;

    const tick = (includeCached = false) => {
      const projected = engine.getProjectedLandmarks(includeCached);
      if (!projected) return;
      const viewportWidth = document.documentElement.clientWidth;
      const viewportHeight = document.documentElement.clientHeight;
      const candidates = [];

      for (let i = 0; i < projected.length; i += 1) {
        const element = refs.current[i];
        const item = projected[i];
        if (!element || !item.visible) continue;

        const active = item.id === selectedId;
        const opacity = active || item.distance <= fullDistance
          ? 1
          : 1 - (item.distance - fullDistance) / (fadeDistance - fullDistance);
        if (opacity < 0.01) continue;

        // 先批量读取尺寸，再写样式。标签锚点位于矩形底边中心。
        const halfWidth = element.offsetWidth / 2;
        const left = item.x - halfWidth;
        const right = item.x + halfWidth;
        const top = item.y - element.offsetHeight;
        const bottom = item.y;
        if (right <= 0 || left >= viewportWidth || bottom <= 0 || top >= viewportHeight) continue;

        candidates.push({
          element, item, active, opacity,
          bounds: {
            left: left - halfGap,
            right: right + halfGap,
            top: top - halfGap,
            bottom: bottom + halfGap,
          },
        });
      }

      candidates.sort((a, b) => Number(b.active) - Number(a.active) || a.item.distance - b.item.distance);
      const placed: LabelBounds[] = [];
      const shown = new Set<HTMLButtonElement>();
      for (const { element, item, opacity, bounds } of candidates) {
        if (placed.length >= maxLabels) break;
        if (placed.some((other) =>
          bounds.left < other.right && bounds.right > other.left &&
          bounds.top < other.bottom && bounds.bottom > other.top,
        )) continue;

        placed.push(bounds);
        shown.add(element);
        const style = element.style;
        const transform = `translate3d(${item.x}px, ${item.y}px, 0px) translate(-50%, -100%)`;
        const alpha = String(Math.round(opacity * 100) / 100);
        const pointerEvents = opacity > 0.4 ? 'auto' : 'none';
        if (style.transform !== transform) style.transform = transform;
        if (style.opacity !== alpha) style.opacity = alpha;
        if (style.visibility !== 'visible') style.visibility = 'visible';
        if (style.pointerEvents !== pointerEvents) style.pointerEvents = pointerEvents;
      }

      for (const element of refs.current) {
        if (!element || shown.has(element)) continue;
        if (element.style.visibility !== 'hidden') element.style.visibility = 'hidden';
        if (element.style.pointerEvents !== 'none') element.style.pointerEvents = 'none';
      }
    };

    tick(true);
    const timer = window.setInterval(tick, UPDATE_INTERVAL_MS);
    return () => window.clearInterval(timer);
  }, [engine, showLabels, mode, landmarks, isMobile, selectedId]);

  if (!showLabels || landmarks.length === 0) return null;

  return (
    <div className="pointer-events-none fixed inset-0 z-10 overflow-hidden">
      {landmarks.map((landmark, index) => {
        const active = landmark.id === selectedId;
        return (
          <button
            key={landmark.id}
            ref={(element) => {
              refs.current[index] = element;
            }}
            type="button"
            onClick={() => {
              useAppStore.getState().selectLandmark(landmark);
              if (isMobile) useAppStore.getState().setMobileSheet('detail');
            }}
            style={{ opacity: 0, visibility: 'hidden', pointerEvents: 'none' }}
            className={`absolute left-0 top-0 whitespace-nowrap rounded-full border backdrop-blur-sm transition-colors ${
              isMobile ? 'px-1.5 py-[1px] text-[10px]' : 'px-2.5 py-0.5 text-[11px]'
            } tracking-wider ${
              active
                ? 'border-jz-gold bg-jz-red/85 text-jz-paper'
                : 'border-jz-gold/40 bg-slate-950/55 text-jz-goldlight hover:border-jz-gold'
            }`}
          >
            {landmark.name}
          </button>
        );
      })}
    </div>
  );
}
