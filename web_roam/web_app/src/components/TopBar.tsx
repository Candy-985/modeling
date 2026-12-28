import { Check, Eye, EyeOff, Map, MapPin, Moon, Sun, Sunrise, Sunset, Volume2, VolumeX } from 'lucide-react';
import { useState } from 'react';
import { TIME_OF_DAY_ORDER, TIME_OF_DAY_PRESETS } from '../engine/timeOfDay';
import { ZONE_ORDER, ZONE_SHORT_LABELS } from '../constants';
import { useIsMobile } from '../hooks/useIsMobile';
import { useAppStore } from '../store/useAppStore';
import type { QualityPreset, TimeOfDayKey, ZoneStatus } from '../types';

const TIME_ICONS: Record<TimeOfDayKey, typeof Sun> = {
  morning: Sunrise,
  noon: Sun,
  sunset: Sunset,
  night: Moon,
};

const QUALITY_OPTIONS: { value: QualityPreset; label: string; title: string }[] = [
  { value: 'smooth', label: '流畅', title: '省电流畅' },
  { value: 'balanced', label: '均衡', title: '标准均衡' },
  { value: 'ultra', label: '高清', title: '高清画质' },
];

function QualitySelector({ mobile = false }: { mobile?: boolean }) {
  const quality = useAppStore((state) => state.qualityPreset);
  const setQuality = useAppStore((state) => state.setQualityPreset);

  return (
    <div role="group" aria-label="画质" className={`glass-pill flex gap-0.5 p-0.5 ${mobile ? 'mt-2.5' : 'shrink-0'}`}>
      {QUALITY_OPTIONS.map(({ value, label, title }) => (
        <button
          key={value}
          type="button"
          aria-pressed={quality === value}
          aria-label={title}
          title={title}
          onClick={() => setQuality(value)}
          className={`whitespace-nowrap rounded-full px-2 text-xs transition ${mobile ? 'min-h-9 flex-1' : 'py-1'} ${
            quality === value ? 'bg-jz-red/75 text-jz-paper' : 'text-slate-200 hover:bg-white/10'
          }`}
        >
          {label}
        </button>
      ))}
    </div>
  );
}

function ZoneChip({ label, status }: { label: string; status: ZoneStatus }) {
  return (
    <span className="flex items-center gap-1.5 rounded-full border border-jz-gold/20 bg-slate-900/50 px-2.5 py-0.5 text-[11px] tracking-wider text-slate-200">
      {status === 'ready' ? (
        <Check className="h-3 w-3 text-emerald-400" />
      ) : status === 'error' ? (
        <span className="h-2 w-2 rounded-full bg-red-400" />
      ) : (
        <span className="h-2.5 w-2.5 animate-spin rounded-full border border-jz-gold/70 border-t-transparent" />
      )}
      {label}
    </span>
  );
}

/** 顶部栏：手机端极窄一行（地标 / 光影 / 地图），桌面端保持完整徽章与状态栏 */
export function TopBar() {
  const isMobile = useIsMobile();
  const timeOfDay = useAppStore((state) => state.timeOfDay);
  const setTimeOfDay = useAppStore((state) => state.setTimeOfDay);
  const showLabels = useAppStore((state) => state.showLabels);
  const toggleLabels = useAppStore((state) => state.toggleLabels);
  const audioEnabled = useAppStore((state) => state.audioEnabled);
  const toggleAudio = useAppStore((state) => state.toggleAudio);
  const fps = useAppStore((state) => state.fps);
  const zoneStatus = useAppStore((state) => state.zoneStatus);
  const mobileSheet = useAppStore((state) => state.mobileSheet);
  const setMobileSheet = useAppStore((state) => state.setMobileSheet);
  const showMobileMap = useAppStore((state) => state.showMobileMap);
  const toggleMobileMap = useAppStore((state) => state.toggleMobileMap);
  const [timeMenuOpen, setTimeMenuOpen] = useState(false);

  if (isMobile) {
    const statuses = ZONE_ORDER.map((zone) => zoneStatus[zone]);
    const statusColor = statuses.includes('error')
      ? 'bg-red-400'
      : statuses.every((status) => status === 'ready')
        ? 'bg-emerald-400'
        : 'bg-amber-400 animate-pulse';
    const CurrentTimeIcon = TIME_ICONS[timeOfDay];

    return (
      <>
        <div className="pointer-events-none fixed inset-x-0 top-0 z-40 safe-top">
          <div className="flex items-center justify-between gap-2 px-3 py-2">
            {/* 紧凑徽标 + 加载状态点 */}
            <div className="pointer-events-auto glass-panel flex items-center gap-2 rounded-full px-2.5 py-1.5">
              <span className="flex h-6 w-6 items-center justify-center rounded-md border border-jz-gold/50 bg-gradient-to-br from-jz-red to-jz-redlight font-serif text-xs font-semibold text-jz-paper">
                纪
              </span>
              <span className="font-serif text-xs tracking-[0.15em] text-jz-paper">纪中 3D</span>
              <span className={`h-1.5 w-1.5 rounded-full ${statusColor}`} title="分区加载状态" />
            </div>

            {/* 三个清晰图标按钮 */}
            <div className="pointer-events-auto flex items-center gap-1.5">
              <button
                type="button"
                aria-label="地标"
                title="地标列表"
                onClick={() => setMobileSheet(mobileSheet === 'landmarks' ? 'none' : 'landmarks')}
                className={`jz-touch-none glass-pill flex h-10 w-10 items-center justify-center rounded-full transition ${
                  mobileSheet === 'landmarks'
                    ? 'bg-gradient-to-br from-jz-red to-jz-redlight text-jz-paper'
                    : 'text-jz-goldlight'
                }`}
              >
                <MapPin className="h-4 w-4" />
              </button>

              <button
                type="button"
                aria-label="光影与设置"
                aria-expanded={timeMenuOpen}
                title="时空光影与性能"
                onClick={() => setTimeMenuOpen((open) => !open)}
                className={`jz-touch-none glass-pill flex h-10 w-10 items-center justify-center rounded-full transition ${
                  timeMenuOpen
                    ? 'bg-gradient-to-br from-jz-red to-jz-redlight text-jz-paper'
                    : 'text-jz-goldlight'
                }`}
              >
                <CurrentTimeIcon className="h-4 w-4" />
              </button>

              <button
                type="button"
                aria-label="地图"
                title="显示 / 隐藏小地图"
                onClick={toggleMobileMap}
                className={`jz-touch-none glass-pill flex h-10 w-10 items-center justify-center rounded-full transition ${
                  showMobileMap
                    ? 'bg-gradient-to-br from-jz-red to-jz-redlight text-jz-paper'
                    : 'text-jz-goldlight'
                }`}
              >
                <Map className="h-4 w-4" />
              </button>
            </div>
          </div>

          {timeMenuOpen ? (
            <div className="pointer-events-auto glass-panel jz-scroll jz-sheet-scroll absolute right-3 top-[calc(env(safe-area-inset-top,0px)+54px)] max-h-[calc(100dvh-env(safe-area-inset-top,0px)-env(safe-area-inset-bottom,0px)-62px)] w-56 overflow-y-auto rounded-2xl p-3">
              <p className="mb-2 text-[10px] tracking-[0.25em] text-jz-goldlight/80">时空光影 · 设置</p>
              <div className="grid grid-cols-2 gap-1.5">
                {TIME_OF_DAY_ORDER.map((key) => {
                  const preset = TIME_OF_DAY_PRESETS[key];
                  const Icon = TIME_ICONS[key];
                  const active = key === timeOfDay;
                  return (
                    <button
                      key={key}
                      type="button"
                      onClick={() => setTimeOfDay(key)}
                      className={`flex items-center justify-center gap-1.5 rounded-lg px-2 py-2 text-xs transition ${
                        active
                          ? 'bg-gradient-to-r from-jz-red to-jz-redlight text-jz-paper'
                          : 'bg-slate-900/50 text-slate-200'
                      }`}
                    >
                      <Icon className="h-3.5 w-3.5" />
                      <span>{preset.label}</span>
                    </button>
                  );
                })}
              </div>
              <QualitySelector mobile />
              <button
                type="button"
                onClick={toggleAudio}
                aria-pressed={audioEnabled}
                title="开启 / 关闭山风、鸟鸣、虫鸣与翠亨钟声"
                className={`mt-2.5 flex w-full items-center justify-between rounded-xl px-2.5 py-2 text-xs transition ${
                  audioEnabled
                    ? 'bg-jz-red/35 text-jz-goldlight ring-1 ring-jz-gold/35'
                    : 'bg-slate-900/50 text-slate-200'
                }`}
              >
                <span className="flex items-center gap-1.5">
                  {audioEnabled ? (
                    <Volume2 className="h-3.5 w-3.5 text-jz-gold" />
                  ) : (
                    <VolumeX className="h-3.5 w-3.5 text-slate-400" />
                  )}
                  <span>环境音 · 山风钟声</span>
                </span>
                <span className={`text-[10px] tracking-wider ${audioEnabled ? 'text-jz-gold' : 'text-slate-400'}`}>
                  {audioEnabled ? '已开启' : '已静音'}
                </span>
              </button>
              <div className="mt-2.5 flex items-center justify-between border-t border-jz-gold/20 pt-2.5">
                <button
                  type="button"
                  onClick={toggleLabels}
                  className="flex items-center gap-1.5 text-xs text-slate-200"
                >
                  {showLabels ? (
                    <Eye className="h-3.5 w-3.5 text-jz-gold" />
                  ) : (
                    <EyeOff className="h-3.5 w-3.5" />
                  )}
                  <span>地标标签</span>
                </button>
                <span className="font-mono text-xs text-jz-goldlight">
                  {fps > 0 ? `${fps} FPS` : '-- FPS'}
                </span>
              </div>
              <div className="mt-2 flex flex-wrap gap-1">
                {ZONE_ORDER.map((zone) => (
                  <ZoneChip key={zone} label={ZONE_SHORT_LABELS[zone]} status={zoneStatus[zone]} />
                ))}
              </div>
            </div>
          ) : null}
        </div>
        {timeMenuOpen ? (
          <div
            className="fixed inset-0 z-[39]"
            onClick={() => setTimeMenuOpen(false)}
            aria-hidden="true"
          />
        ) : null}
      </>
    );
  }

  return (
    <div className="pointer-events-none fixed inset-x-0 top-0 z-30 flex items-start justify-between gap-3 p-3 sm:p-4">
      <div className="pointer-events-auto glass-panel rounded-2xl px-4 py-3">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-jz-gold/40 bg-gradient-to-br from-jz-red to-jz-redlight font-serif text-base font-semibold text-jz-paper">
            纪
          </div>
          <div>
            <p className="font-serif text-sm font-semibold tracking-[0.2em] text-jz-paper sm:text-base">
              中山纪念中学
            </p>
            <p className="font-kai text-[11px] tracking-[0.3em] text-jz-goldlight/85">
              翠亨 · 3D 校园漫游
            </p>
          </div>
        </div>
        <div className="mt-2.5 flex flex-wrap items-center gap-1.5">
          {ZONE_ORDER.map((zone) => (
            <ZoneChip key={zone} label={ZONE_SHORT_LABELS[zone]} status={zoneStatus[zone]} />
          ))}
        </div>
      </div>

      <div className="pointer-events-auto flex flex-col items-end gap-2">
        <div className="glass-pill flex items-center gap-1 p-1">
          {TIME_OF_DAY_ORDER.map((key) => {
            const preset = TIME_OF_DAY_PRESETS[key];
            const Icon = TIME_ICONS[key];
            const active = key === timeOfDay;
            return (
              <button
                key={key}
                type="button"
                onClick={() => setTimeOfDay(key)}
                title={preset.subtitle}
                className={`flex items-center gap-1.5 rounded-full px-2.5 py-1.5 text-xs transition ${
                  active
                    ? 'bg-gradient-to-r from-jz-red to-jz-redlight text-jz-paper shadow-sm'
                    : 'text-slate-200 hover:bg-white/10'
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                <span className="hidden tracking-wider md:inline">{preset.label}</span>
              </button>
            );
          })}
        </div>

        <div className="flex items-center gap-2">
          <QualitySelector />
          <button
            type="button"
            onClick={toggleAudio}
            aria-pressed={audioEnabled}
            className={`glass-pill flex items-center gap-1.5 px-3 py-1.5 text-xs tracking-wider transition ${
              audioEnabled
                ? 'text-jz-goldlight ring-1 ring-jz-gold/50'
                : 'text-slate-200 hover:bg-slate-900/70'
            }`}
            title={audioEnabled ? '关闭环境音（山风 / 鸟鸣 / 虫鸣 / 钟声）' : '开启环境音（山风 / 鸟鸣 / 虫鸣 / 钟声）'}
          >
            {audioEnabled ? (
              <Volume2 className="h-3.5 w-3.5 text-jz-gold" />
            ) : (
              <VolumeX className="h-3.5 w-3.5" />
            )}
            <span className="hidden sm:inline">{audioEnabled ? '环境音开' : '环境音'}</span>
          </button>
          <button
            type="button"
            onClick={toggleLabels}
            className="glass-pill flex items-center gap-1.5 px-3 py-1.5 text-xs tracking-wider text-slate-200 transition hover:bg-slate-900/70"
            title="显示 / 隐藏建筑名称悬浮标签"
          >
            {showLabels ? <Eye className="h-3.5 w-3.5 text-jz-gold" /> : <EyeOff className="h-3.5 w-3.5" />}
            <span className="hidden sm:inline">地标标签</span>
          </button>
          <div className="glass-pill px-3 py-1.5 font-mono text-xs text-jz-goldlight">
            {fps > 0 ? `${fps} FPS` : '-- FPS'}
          </div>
        </div>
      </div>
    </div>
  );
}
