import { useEffect, useRef } from 'react';
import { FloatingLabels } from './components/FloatingLabels';
import { LandmarkCard } from './components/LandmarkCard';
import { LandmarkSidebar } from './components/LandmarkSidebar';
import { LoadingScreen } from './components/LoadingScreen';
import { Minimap } from './components/Minimap';
import { MobileControls } from './components/MobileControls';
import { ModeSwitcher } from './components/ModeSwitcher';
import { PhotoFrameModal } from './components/PhotoFrameModal';
import { TopBar } from './components/TopBar';
import { WalkHints } from './components/WalkHints';
import { WorldEngine } from './engine/WorldEngine';
import { detectMobile } from './hooks/useIsMobile';
import { useAppStore } from './store/useAppStore';

export default function App() {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const phase = useAppStore((state) => state.phase);
  const toast = useAppStore((state) => state.toast);
  const engine = useAppStore((state) => state.engine);
  const audioEnabled = useAppStore((state) => state.audioEnabled);
  const selectedLandmark = useAppStore((state) => state.selectedLandmark);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const engine = new WorldEngine(container, {
      onProgress: (progress, label, loadedBytes, totalBytes) => {
        useAppStore.getState().setProgress(progress * 100, label, loadedBytes, totalBytes);
      },
      onLandmarkSelect: (landmark) => {
        const store = useAppStore.getState();
        store.selectLandmark(landmark, { fly: false });
        if (detectMobile()) store.setMobileSheet('detail');
      },
      onReady: () => {
        const data = engine.getData();
        if (data) {
          useAppStore.getState().setLandmarks(data.landmarks, data.world_bounds);
        }
        useAppStore.getState().setZoneStatus('zone_01_heritage_core', 'ready');
        useAppStore.getState().setReady();
      },
      onError: (message) => {
        useAppStore.getState().setError(message);
      },
      onZoneStatus: (zone, status) => {
        useAppStore.getState().setZoneStatus(zone, status);
      },
      onFps: (fps) => {
        useAppStore.getState().setFps(fps);
      },
      onModeChange: (mode) => {
        useAppStore.getState().applyModeFromEngine(mode);
      },
      onTourStep: (index, name) => {
        useAppStore.getState().setTourStep(index, name);
      },
    });

    const store = useAppStore.getState();
    engine.setQualityPreset(store.qualityPreset);
    store.setEngine(engine);
    engine.init().catch((error) => {
      console.error('[App] 引擎初始化失败', error);
    });

    return () => {
      useAppStore.getState().setEngine(null);
      engine.dispose();
    };
  }, []);

  useEffect(() => {
    engine?.setAudioEnabled(audioEnabled);
  }, [engine, audioEnabled]);

  useEffect(() => {
    engine?.setSelectedLandmark(selectedLandmark);
  }, [engine, selectedLandmark]);

  useEffect(() => {
    if (phase !== 'ready' || engine?.isMobile) return;

    const handleShortcut = (event: KeyboardEvent) => {
      if (event.repeat || event.isComposing || event.defaultPrevented ||
          event.altKey || event.ctrlKey || event.metaKey) return;
      const target = event.target;
      if (target instanceof HTMLElement &&
          (target.isContentEditable || target.closest('input, textarea, select, [role="textbox"]'))) return;

      const store = useAppStore.getState();
      switch (event.key.toLowerCase()) {
        case '1': store.setMode('walk'); break;
        case '2': store.setMode('orbit'); break;
        case '3': store.setMode('tour'); break;
        case 'm': store.toggleAudio(); break;
        case 'l': store.toggleLabels(); break;
        case 'r': store.resetToGate(); break;
        case 'escape':
          if (store.photoDataUrl) store.closePhoto();
          else if (store.selectedLandmark) store.clearSelection();
          else return;
          break;
        default: return;
      }
      event.preventDefault();
    };

    window.addEventListener('keydown', handleShortcut);
    return () => window.removeEventListener('keydown', handleShortcut);
  }, [engine, phase]);

  useEffect(() => {
    if (!toast) return;
    const timer = window.setTimeout(() => {
      useAppStore.getState().clearToast();
    }, 3200);
    return () => window.clearTimeout(timer);
  }, [toast]);

  return (
    <div className="relative h-full w-full overflow-hidden bg-[#0b1220]">
      <div ref={containerRef} className="absolute inset-0" />

      {phase === 'ready' ? (
        <>
          <FloatingLabels />
          <TopBar />
          <LandmarkSidebar />
          <LandmarkCard />
          <Minimap />
          <MobileControls />
          <WalkHints />
          <ModeSwitcher />
          <PhotoFrameModal />
        </>
      ) : null}

      <LoadingScreen />

      {toast ? (
        <div className="pointer-events-none fixed left-1/2 top-24 z-50 -translate-x-1/2 rounded-full border border-jz-gold/40 bg-slate-950/80 px-4 py-2 text-xs tracking-wider text-jz-goldlight backdrop-blur-md">
          {toast}
        </div>
      ) : null}
    </div>
  );
}
