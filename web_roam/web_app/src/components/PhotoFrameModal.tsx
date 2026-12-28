import { Download, X } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { useIsMobile } from '../hooks/useIsMobile';
import { useAppStore } from '../store/useAppStore';
import { drawPostcard } from '../utils/postcard';

/** 明信片预览弹窗：3D 截图 + 复古国风相框 + 红印章 + 时段水印，点击按钮或长按预览图均可保存 PNG */
export function PhotoFrameModal() {
  const isMobile = useIsMobile();
  const photoDataUrl = useAppStore((state) => state.photoDataUrl);
  const closePhoto = useAppStore((state) => state.closePhoto);
  const timeOfDay = useAppStore((state) => state.timeOfDay);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const pressTimer = useRef<number | null>(null);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!photoDataUrl) {
      setReady(false);
      setError(null);
      return;
    }

    const image = new Image();
    image.onload = () => {
      const canvas = canvasRef.current;
      if (!canvas) return;
      drawPostcard(canvas, image, timeOfDay);
      setReady(true);
      setError(null);
    };
    image.onerror = () => setError('截图解析失败，请重试');
    image.src = photoDataUrl;
  }, [photoDataUrl, timeOfDay]);

  const handleDownload = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    canvas.toBlob((blob) => {
      if (!blob) return;
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `翠亨记忆1934_${Date.now()}.png`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
      useAppStore.getState().showToast('明信片已保存 PNG');
    }, 'image/png');
  };

  const cancelLongPress = () => {
    if (pressTimer.current !== null) {
      window.clearTimeout(pressTimer.current);
      pressTimer.current = null;
    }
  };

  const startLongPress = () => {
    if (!ready) return;
    cancelLongPress();
    pressTimer.current = window.setTimeout(() => {
      pressTimer.current = null;
      handleDownload();
    }, 500);
  };

  useEffect(() => cancelLongPress, []);

  if (!photoDataUrl) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/75 p-2 backdrop-blur-sm sm:p-4">
      <div className="glass-panel safe-top safe-bottom relative flex max-h-[94vh] w-full max-w-3xl flex-col rounded-2xl p-3 sm:p-4">
        <div className="flex items-center justify-between border-b border-jz-gold/20 pb-3">
          <div>
            <p className="font-serif text-base tracking-[0.2em] text-jz-paper">明信片预览</p>
            <p className="font-kai text-xs tracking-[0.25em] text-jz-goldlight/85">
              中山纪念中学 · 翠亨记忆 1934
            </p>
          </div>
          <button
            type="button"
            onClick={closePhoto}
            className="rounded-full p-1.5 text-slate-300 transition hover:bg-white/10"
            title="关闭"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="mt-3 flex min-h-0 flex-1 items-center justify-center overflow-auto">
          {error ? (
            <p className="py-16 text-sm text-red-200">{error}</p>
          ) : (
            <canvas
              ref={canvasRef}
              onPointerDown={startLongPress}
              onPointerUp={cancelLongPress}
              onPointerLeave={cancelLongPress}
              onPointerCancel={cancelLongPress}
              onContextMenu={(event) => event.preventDefault()}
              className="jz-touch-none max-h-[56vh] w-auto max-w-full rounded-lg shadow-lg sm:max-h-[62vh]"
            />
          )}
        </div>

        {isMobile ? (
          <p className="mt-2 text-center text-[10px] tracking-wider text-jz-goldlight/70">
            长按预览图或点下方按钮保存明信片 PNG
          </p>
        ) : null}

        <div className="mt-3 flex flex-wrap items-center justify-end gap-2 sm:mt-4">
          <button
            type="button"
            onClick={closePhoto}
            className="rounded-full border border-jz-gold/30 px-4 py-2 text-xs tracking-wider text-slate-200 transition hover:bg-white/10"
          >
            继续漫游
          </button>
          <button
            type="button"
            onClick={handleDownload}
            disabled={!ready}
            className="flex items-center gap-1.5 rounded-full bg-gradient-to-r from-jz-gold to-jz-goldlight px-4 py-2 text-xs font-medium tracking-wider text-jz-ink transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Download className="h-4 w-4" />
            <span>下载明信片 PNG</span>
          </button>
        </div>
      </div>
    </div>
  );
}
