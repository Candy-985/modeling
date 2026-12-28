import { useEffect, useState } from 'react';

/**
 * 识别移动端：粗指针 / 触摸设备 / 窄屏 / 手机横屏（如 844×390）。
 * 桌面端（>=768px 且无触摸）保持 false，完整沿用桌面布局。
 */
export function detectMobile(): boolean {
  if (typeof window === 'undefined') return false;
  const coarse = window.matchMedia?.('(pointer: coarse)').matches ?? false;
  const touchCapable = (navigator.maxTouchPoints ?? 0) > 0;
  const narrow = window.innerWidth < 768;
  const shortLandscape = window.innerHeight <= 500 && window.innerWidth <= 900;
  return coarse || touchCapable || narrow || shortLandscape;
}

export function useIsMobile(): boolean {
  const [mobile, setMobile] = useState(detectMobile);

  useEffect(() => {
    const update = () => setMobile(detectMobile());
    window.addEventListener('resize', update);
    window.addEventListener('orientationchange', update);
    const query = window.matchMedia?.('(pointer: coarse)');
    query?.addEventListener?.('change', update);
    return () => {
      window.removeEventListener('resize', update);
      window.removeEventListener('orientationchange', update);
      query?.removeEventListener?.('change', update);
    };
  }, []);

  return mobile;
}
