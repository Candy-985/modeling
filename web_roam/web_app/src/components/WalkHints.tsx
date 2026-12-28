import { ArrowDown, ArrowLeft, ArrowRight, ArrowUp } from 'lucide-react';
import { useIsMobile } from '../hooks/useIsMobile';
import { useAppStore } from '../store/useAppStore';
import type { VirtualAction } from '../engine/PlayerController';

interface PadButtonProps {
  action: VirtualAction;
  label: string;
  className?: string;
  children: React.ReactNode;
}

function PadButton({ action, label, className = '', children }: PadButtonProps) {
  const setActive = (active: boolean) => {
    useAppStore.getState().engine?.setVirtualInput(action, active);
  };

  return (
    <button
      type="button"
      aria-label={label}
      onPointerDown={(event) => {
        event.preventDefault();
        setActive(true);
      }}
      onPointerUp={() => setActive(false)}
      onPointerLeave={() => setActive(false)}
      onPointerCancel={() => setActive(false)}
      className={`glass-pill flex h-10 w-10 items-center justify-center text-jz-goldlight active:bg-jz-red/70 ${className}`}
    >
      {children}
    </button>
  );
}

/** 步行模式的操作提示 + 触控虚拟按键 */
export function WalkHints() {
  const isMobile = useIsMobile();
  const mode = useAppStore((state) => state.mode);

  // 手机端触控由 MobileControls 的双区多点触控接管
  if (isMobile || mode !== 'walk') return null;

  return (
    <>
      <div className="glass-panel pointer-events-none fixed bottom-20 left-3 z-20 hidden rounded-xl px-3.5 py-2.5 text-[11px] leading-relaxed text-slate-200 sm:bottom-24 sm:left-4 md:block">
        <p className="tracking-widest text-jz-goldlight">校园漫步 · 操作</p>
        <p className="mt-1">W A S D / 方向键　移动</p>
        <p>Shift　奔跑　·　空格　跳跃</p>
        <p>按住鼠标 / 手指拖拽　旋转视角</p>
      </div>

      <div className="fixed bottom-20 left-3 z-20 flex items-end gap-3 md:hidden">
        <div className="grid grid-cols-3 gap-1.5">
          <span />
          <PadButton action="forward" label="前进">
            <ArrowUp className="h-4 w-4" />
          </PadButton>
          <span />
          <PadButton action="left" label="左移">
            <ArrowLeft className="h-4 w-4" />
          </PadButton>
          <PadButton action="back" label="后退">
            <ArrowDown className="h-4 w-4" />
          </PadButton>
          <PadButton action="right" label="右移">
            <ArrowRight className="h-4 w-4" />
          </PadButton>
        </div>
        <div className="flex flex-col gap-1.5">
          <PadButton action="jump" label="跳跃" className="text-[11px]">
            跳
          </PadButton>
          <PadButton action="run" label="奔跑" className="text-[11px]">
            跑
          </PadButton>
        </div>
      </div>
    </>
  );
}
