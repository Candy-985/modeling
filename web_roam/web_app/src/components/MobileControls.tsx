import { ArrowUp, RotateCcw } from 'lucide-react';
import { useEffect, useRef } from 'react';
import { useIsMobile } from '../hooks/useIsMobile';
import { useAppStore } from '../store/useAppStore';

/** 摇杆最大行程（px），配合 100px 外圈与 40px 摇杆头（50 半径 = 30 行程 + 20 半径），推动超过 0.82 倍行程即自动疾跑 */
const MAX_RADIUS = 30;
const SPRINT_THRESHOLD = 0.82;

function applyStick(
  clientX: number,
  clientY: number,
  rect: DOMRect,
  base: HTMLDivElement,
  knob: HTMLDivElement | null,
): void {
  const cx = rect.left + rect.width / 2;
  const cy = rect.top + rect.height / 2;
  let dx = clientX - cx;
  let dy = clientY - cy;
  const distance = Math.hypot(dx, dy);
  const magnitude = Math.min(1, distance / MAX_RADIUS);

  if (distance > MAX_RADIUS) {
    dx = (dx / distance) * MAX_RADIUS;
    dy = (dy / distance) * MAX_RADIUS;
  }

  if (knob) {
    knob.style.transform = `translate3d(calc(-50% + ${dx.toFixed(1)}px), calc(-50% + ${dy.toFixed(
      1,
    )}px), 0)`;
  }
  const sprint = magnitude > SPRINT_THRESHOLD;
  base.style.borderColor = sprint ? 'rgba(230, 207, 156, 0.95)' : 'rgba(201, 162, 90, 0.45)';
  // y 取反：屏幕向上推 = 向前走
  useAppStore.getState().engine?.setVirtualMove(dx / MAX_RADIUS, -dy / MAX_RADIUS, sprint);
}

function resetStickVisual(base: HTMLDivElement | null, knob: HTMLDivElement | null): void {
  if (knob) knob.style.transform = 'translate3d(-50%, -50%, 0)';
  if (base) base.style.borderColor = 'rgba(201, 162, 90, 0.45)';
  useAppStore.getState().engine?.setVirtualMove(0, 0, false);
}

/**
 * 游戏级双区多点触控（walk 模式手机端）：
 * - 左下 360° 模拟摇杆（100×100）：独立追踪 touch.identifier，支持边走边转头；
 * - 右下跳跃（64×64）与视角回正（48×48）动作区，两者底边统一抬至 60px 避开最底部模式胶囊；
 * - 右半屏单指环顾由 PlayerController 按 pointerId 接管，与摇杆彻底隔离。
 */
export function MobileControls() {
  const isMobile = useIsMobile();
  const mode = useAppStore((state) => state.mode);
  const baseRef = useRef<HTMLDivElement | null>(null);
  const knobRef = useRef<HTMLDivElement | null>(null);
  const stickTouchId = useRef<number | null>(null);
  const mouseActive = useRef(false);

  const visible = isMobile && mode === 'walk';

  useEffect(() => {
    if (!visible) return;
    const base = baseRef.current;
    const knob = knobRef.current;
    if (!base) return;

    const reset = () => {
      stickTouchId.current = null;
      mouseActive.current = false;
      resetStickVisual(base, knob);
    };

    const onTouchStart = (event: TouchEvent) => {
      event.preventDefault();
      event.stopPropagation();
      if (stickTouchId.current !== null) return;
      const touch = event.changedTouches[0];
      if (!touch) return;
      stickTouchId.current = touch.identifier;
      applyStick(touch.clientX, touch.clientY, base.getBoundingClientRect(), base, knob);
    };

    const onTouchMove = (event: TouchEvent) => {
      event.preventDefault();
      event.stopPropagation();
      const id = stickTouchId.current;
      if (id === null) return;
      const touch =
        Array.from(event.changedTouches).find((item) => item.identifier === id) ??
        Array.from(event.touches).find((item) => item.identifier === id);
      if (!touch) {
        reset();
        return;
      }
      applyStick(touch.clientX, touch.clientY, base.getBoundingClientRect(), base, knob);
    };

    const onTouchEnd = (event: TouchEvent) => {
      const id = stickTouchId.current;
      if (id === null) return;
      if (Array.from(event.changedTouches).some((item) => item.identifier === id)) {
        event.preventDefault();
        event.stopPropagation();
        reset();
      }
    };

    base.addEventListener('touchstart', onTouchStart, { passive: false });
    base.addEventListener('touchmove', onTouchMove, { passive: false });
    base.addEventListener('touchend', onTouchEnd, { passive: false });
    base.addEventListener('touchcancel', onTouchEnd, { passive: false });

    return () => {
      base.removeEventListener('touchstart', onTouchStart);
      base.removeEventListener('touchmove', onTouchMove);
      base.removeEventListener('touchend', onTouchEnd);
      base.removeEventListener('touchcancel', onTouchEnd);
      reset();
    };
  }, [visible]);

  if (!visible) return null;

  const handleMousePointer = (
    event: React.PointerEvent<HTMLDivElement>,
    type: 'down' | 'move' | 'up',
  ) => {
    if (event.pointerType !== 'mouse') return;
    event.preventDefault();
    event.stopPropagation();
    const base = baseRef.current;
    if (!base) return;

    if (type === 'down') {
      mouseActive.current = true;
      base.setPointerCapture(event.pointerId);
      applyStick(event.clientX, event.clientY, base.getBoundingClientRect(), base, knobRef.current);
    } else if (type === 'move' && mouseActive.current) {
      applyStick(event.clientX, event.clientY, base.getBoundingClientRect(), base, knobRef.current);
    } else if (type === 'up' && mouseActive.current) {
      mouseActive.current = false;
      if (base.hasPointerCapture(event.pointerId)) base.releasePointerCapture(event.pointerId);
      resetStickVisual(base, knobRef.current);
    }
  };

  return (
    <div className="jz-touch-none pointer-events-none fixed inset-0 z-30">
      {/* 左下角 360° 模拟虚拟摇杆 */}
      <div
        ref={baseRef}
        onPointerDown={(event) => handleMousePointer(event, 'down')}
        onPointerMove={(event) => handleMousePointer(event, 'move')}
        onPointerUp={(event) => handleMousePointer(event, 'up')}
        onPointerCancel={(event) => handleMousePointer(event, 'up')}
        aria-label="移动摇杆"
        className="jz-touch-none pointer-events-auto absolute rounded-full border border-jz-gold/45 bg-slate-950/50 backdrop-blur-md"
        style={{
          left: 'calc(env(safe-area-inset-left, 0px) + 12px)',
          bottom: 'calc(env(safe-area-inset-bottom, 0px) + 60px)',
          width: 100,
          height: 100,
        }}
      >
        <div className="pointer-events-none absolute inset-0 flex items-center justify-center text-[10px] tracking-[0.25em] text-jz-goldlight/55">
          移动
        </div>
        <div
          ref={knobRef}
          className="pointer-events-none absolute left-1/2 top-1/2 h-10 w-10 rounded-full border border-jz-gold/70 bg-gradient-to-br from-jz-red/90 to-jz-redlight/80 shadow-lg"
          style={{ transform: 'translate3d(-50%, -50%, 0)' }}
        />
      </div>

      {/* 右下角动作区：视角回正 + 跳跃（均 >= 48×48px） */}
      <div
        className="pointer-events-auto absolute flex items-end gap-2.5"
        style={{
          right: 'calc(env(safe-area-inset-right, 0px) + 12px)',
          bottom: 'calc(env(safe-area-inset-bottom, 0px) + 60px)',
        }}
      >
        <button
          type="button"
          aria-label="视角回正"
          title="视角回正 / 面向牌坊"
          onPointerDown={(event) => {
            event.preventDefault();
            event.stopPropagation();
            useAppStore.getState().engine?.resetView();
          }}
          className="jz-touch-none glass-pill flex h-12 w-12 items-center justify-center rounded-full text-jz-goldlight active:bg-jz-red/70"
        >
          <RotateCcw className="h-4 w-4" />
        </button>

        <button
          type="button"
          aria-label="跳跃"
          title="跳跃"
          onPointerDown={(event) => {
            event.preventDefault();
            event.stopPropagation();
            useAppStore.getState().engine?.triggerJump();
          }}
          className="jz-touch-none flex h-16 w-16 flex-col items-center justify-center rounded-full border border-jz-gold/60 bg-gradient-to-br from-jz-gold to-jz-goldlight text-jz-ink shadow-lg active:brightness-90"
        >
          <ArrowUp className="h-4 w-4" />
          <span className="text-[11px] font-medium tracking-widest">跳跃</span>
        </button>
      </div>
    </div>
  );
}
