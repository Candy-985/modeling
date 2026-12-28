import { ChevronDown, ChevronLeft, ChevronRight, MapPin, Search, X } from 'lucide-react';
import { useEffect, useId, useMemo, useRef, useState } from 'react';
import {
  CATEGORY_ORDER,
  getCategoryColor,
  getCategoryKey,
  getCategoryLabel,
  getZoneLabel,
  getZoneMarker,
} from '../constants';
import { useIsMobile } from '../hooks/useIsMobile';
import { useAppStore } from '../store/useAppStore';
import type { Landmark } from '../types';

function normalizeSearch(value: string) {
  return value.normalize('NFKC').toLowerCase();
}

/** 左侧分类列表（桌面）/ 底部滑出抽屉（手机），点击地标一键飞抵 / 传送 */
export function LandmarkSidebar() {
  const isMobile = useIsMobile();
  const landmarks = useAppStore((state) => state.landmarks);
  const selected = useAppStore((state) => state.selectedLandmark);
  const selectLandmark = useAppStore((state) => state.selectLandmark);
  const mobileSheet = useAppStore((state) => state.mobileSheet);
  const setMobileSheet = useAppStore((state) => state.setMobileSheet);
  const [open, setOpen] = useState(true);
  const [query, setQuery] = useState('');
  const [collapsedGroups, setCollapsedGroups] = useState<string[]>([]);
  const [collapsedSearchGroups, setCollapsedSearchGroups] = useState<string[]>([]);
  const inputRef = useRef<HTMLInputElement>(null);
  const listRef = useRef<HTMLDivElement>(null);
  const sheetRef = useRef<HTMLElement>(null);
  const groupId = useId();
  const searchQuery = normalizeSearch(query).trim();
  const searching = searchQuery.length > 0;

  const groups = useMemo(() => {
    const byCategory = new Map(
      CATEGORY_ORDER.map((category) => [category, [] as Landmark[]] as const),
    );
    const terms = searchQuery ? searchQuery.split(/\s+/) : [];

    for (const item of landmarks) {
      const category = getCategoryKey(item.category);
      if (terms.length > 0) {
        const text = normalizeSearch([
          item.name, item.category, getCategoryLabel(category), item.description,
          getZoneLabel(item.zone), getZoneMarker(item.zone).label,
        ].join(' '));
        if (!terms.every((term) => text.includes(term))) continue;
      }
      byCategory.get(category)?.push(item);
    }
    return Array.from(byCategory, ([category, items]) => ({ category, items }))
      .filter(({ items }) => items.length > 0);
  }, [landmarks, searchQuery]);
  const matchCount = groups.reduce((count, group) => count + group.items.length, 0);
  const sheetOpen = isMobile && mobileSheet === 'landmarks' && landmarks.length > 0;

  useEffect(() => {
    const sheet = sheetRef.current;
    const viewport = window.visualViewport;
    if (!sheetOpen || !sheet || !viewport) return;

    // 手机软键盘可能只缩小可视区域，把抽屉留在键盘上方。
    const fitSheet = () => {
      const inset = Math.max(0, window.innerHeight - viewport.height - viewport.offsetTop);
      sheet.style.bottom = inset > 0 ? `${inset}px` : '';
      sheet.style.maxHeight = inset > 0 ? `min(55vh, ${viewport.height}px)` : '';
    };
    fitSheet();
    viewport.addEventListener('resize', fitSheet);
    viewport.addEventListener('scroll', fitSheet);
    return () => {
      viewport.removeEventListener('resize', fitSheet);
      viewport.removeEventListener('scroll', fitSheet);
    };
  }, [sheetOpen]);

  if (landmarks.length === 0) return null;

  const updateQuery = (value: string) => {
    setQuery(value);
    setCollapsedSearchGroups([]);
    if (listRef.current) listRef.current.scrollTop = 0;
  };

  const searchBox = (
    <div className="shrink-0 px-3 pb-2 pt-2">
      <div className="relative flex items-center rounded-xl border border-jz-gold/30 bg-white/[0.07] shadow-inner transition focus-within:border-jz-gold/70 focus-within:ring-1 focus-within:ring-jz-gold/30">
        <Search aria-hidden="true" className="pointer-events-none absolute left-3 h-4 w-4 text-jz-goldlight" />
        <input
          ref={inputRef}
          type="text"
          role="searchbox"
          inputMode="search"
          aria-label="搜索地标"
          autoComplete="off"
          value={query}
          onChange={(event) => updateQuery(event.target.value)}
          placeholder="搜地标、分类或简介"
          className={`w-full min-w-0 select-text rounded-xl bg-transparent py-2 pl-9 pr-11 text-jz-paper outline-none placeholder:text-slate-400 ${isMobile ? 'min-h-11 text-base' : 'text-xs'}`}
        />
        {query && (
          <button
            type="button"
            aria-label="清除搜索"
            onMouseDown={(event) => event.preventDefault()}
            onClick={() => {
              updateQuery('');
              inputRef.current?.focus();
            }}
            className="absolute inset-y-0 right-0 grid w-11 place-items-center rounded-r-xl text-slate-300 transition hover:text-jz-paper focus-visible:outline focus-visible:outline-jz-gold"
          >
            <X aria-hidden="true" className="h-4 w-4" />
          </button>
        )}
      </div>
      <p role="status" className="sr-only">
        {searching ? `找到 ${matchCount} 处地标` : `共 ${landmarks.length} 处地标`}
      </p>
    </div>
  );

  const listContent = (onPick: (landmark: Landmark) => void) => {
    if (matchCount === 0) {
      return <p className="px-3 py-5 text-center text-sm text-slate-300">没有找到匹配的地标</p>;
    }

    const collapsed = searching ? collapsedSearchGroups : collapsedGroups;
    const setCollapsed = searching ? setCollapsedSearchGroups : setCollapsedGroups;
    return groups.map((group) => {
      const { category } = group;
      const expanded = !collapsed.includes(category);
      const listId = `${groupId}-${category}`;
      return (
        <div key={category} className="mb-2 last:mb-0">
          <h3>
            <button
              type="button"
              aria-expanded={expanded}
              aria-controls={listId}
              onClick={() => setCollapsed((current) =>
                current.includes(category)
                  ? current.filter((item) => item !== category)
                  : [...current, category],
              )}
              className={`flex w-full items-center gap-2 rounded-lg bg-white/5 px-2.5 py-1.5 text-left text-xs text-jz-goldlight transition hover:bg-white/10 ${isMobile ? 'min-h-11' : ''}`}
            >
              <span aria-hidden="true" className="h-2 w-2 shrink-0 rounded-full" style={{ backgroundColor: getCategoryColor(category) }} />
              <span className="flex-1 tracking-wide">{getCategoryLabel(category)}</span>
              <span aria-label={`${group.items.length} 处地标`} className="rounded-full bg-black/20 px-1.5 py-0.5 text-[10px] tabular-nums">
                {group.items.length}
              </span>
              <ChevronDown aria-hidden="true" className={`h-3.5 w-3.5 shrink-0 transition-transform ${expanded ? '' : '-rotate-90'}`} />
            </button>
          </h3>
          <ul id={listId} hidden={!expanded} className="mt-0.5 space-y-0.5">
            {group.items.map((landmark) => {
              const active = selected?.id === landmark.id;
              const zone = getZoneMarker(landmark.zone);
              return (
                <li key={landmark.id}>
                  <button
                    type="button"
                    onClick={() => onPick(landmark)}
                    aria-current={active ? 'true' : undefined}
                    className={`flex w-full flex-col justify-center gap-0.5 rounded-lg px-2.5 py-1.5 text-left text-xs transition ${isMobile ? 'min-h-11' : ''} ${
                      active
                        ? 'bg-gradient-to-r from-jz-red/80 to-jz-redlight/60 text-jz-paper'
                        : 'text-slate-200 hover:bg-white/10'
                    }`}
                  >
                    <span className="tracking-wide">{landmark.name}</span>
                    <span className="flex items-center gap-1.5 text-[10px] text-slate-300">
                      <span aria-hidden="true" className="h-1.5 w-1.5 shrink-0 rounded-full" style={{ backgroundColor: zone.color }} />
                      {zone.label}
                    </span>
                  </button>
                </li>
              );
            })}
          </ul>
        </div>
      );
    });
  };

  if (isMobile) {
    if (mobileSheet !== 'landmarks') return null;
    return (
      <>
        <div
          className="fixed inset-0 z-[44] bg-slate-950/45"
          onClick={() => setMobileSheet('none')}
          aria-hidden="true"
        />
        <aside ref={sheetRef} aria-label="纪中地标" className="glass-panel safe-bottom fixed inset-x-0 bottom-0 z-[45] flex max-h-[55vh] flex-col rounded-t-2xl">
          <div className="flex shrink-0 justify-center pt-2">
            <span className="h-1 w-10 rounded-full bg-jz-gold/45" />
          </div>
          <div className="flex shrink-0 items-center justify-between px-4 pb-2 pt-2">
            <div className="flex items-center gap-2">
              <MapPin className="h-4 w-4 text-jz-gold" />
              <span className="font-serif text-sm tracking-[0.2em] text-jz-paper">纪中地标</span>
              <span className="rounded-full bg-jz-gold/20 px-2 py-0.5 text-[10px] text-jz-goldlight">
                {landmarks.length}
              </span>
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
          {searchBox}
          <div ref={listRef} className="jz-scroll jz-sheet-scroll min-h-0 flex-1 overflow-y-auto px-3 pb-3">
            {listContent((landmark) => {
              selectLandmark(landmark);
              setMobileSheet('detail');
            })}
          </div>
        </aside>
      </>
    );
  }

  if (!open) {
    return (
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="glass-panel fixed left-3 top-28 z-20 flex items-center gap-1.5 rounded-full px-3 py-2 text-xs tracking-wider text-jz-goldlight transition hover:bg-slate-900/70 sm:left-4"
        title="展开地标列表"
      >
        <MapPin className="h-3.5 w-3.5" />
        <span>地标 {landmarks.length}</span>
        <ChevronRight className="h-3.5 w-3.5" />
      </button>
    );
  }

  return (
    <aside aria-label="纪中地标" className="glass-panel fixed left-3 top-28 z-20 hidden max-h-[calc(100dvh-8rem)] w-60 flex-col rounded-2xl sm:left-4 md:flex">
      <div className="flex shrink-0 items-center justify-between border-b border-jz-gold/20 px-3.5 py-2.5">
        <div className="flex items-center gap-2">
          <MapPin className="h-4 w-4 text-jz-gold" />
          <span className="font-serif text-sm tracking-[0.2em] text-jz-paper">纪中地标</span>
          <span className="rounded-full bg-jz-gold/20 px-2 py-0.5 text-[10px] text-jz-goldlight">
            {landmarks.length}
          </span>
        </div>
        <button
          type="button"
          onClick={() => setOpen(false)}
          className="rounded-full p-1 text-slate-300 transition hover:bg-white/10"
          title="收起列表"
        >
          <ChevronLeft className="h-4 w-4" />
        </button>
      </div>

      {searchBox}
      <div ref={listRef} className="jz-scroll max-h-[52vh] min-h-0 overflow-y-auto px-2 pb-2">
        {listContent(selectLandmark)}
      </div>
    </aside>
  );
}
