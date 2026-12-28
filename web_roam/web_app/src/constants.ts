import type { ZoneId } from './types';

export const ZONE_ORDER: ZoneId[] = [
  'zone_01_heritage_core',
  'zone_02_campus_modern',
  'zone_03_foliage',
];

export const ZONE_LABELS: Record<ZoneId, string> = {
  zone_01_heritage_core: '核心中轴文保区',
  zone_02_campus_modern: '外围现代校园区',
  zone_03_foliage: '园林与林带',
};

export const ZONE_SHORT_LABELS: Record<ZoneId, string> = {
  zone_01_heritage_core: '核心中轴',
  zone_02_campus_modern: '现代校园',
  zone_03_foliage: '园林林带',
};

const ZONE_COLORS: Record<ZoneId, string> = {
  zone_01_heritage_core: '#d9634f',
  zone_02_campus_modern: '#58b08a',
  zone_03_foliage: '#7fbf6a',
};

const CATEGORIES = {
  gate: { label: '门楼牌坊', color: '#e99278' },
  plaza: { label: '广场台地', color: '#dcb777' },
  heritage_hall: { label: '文保堂馆', color: '#e67e72' },
  memorial: { label: '纪念碑刻', color: '#dca58d' },
  observatory: { label: '天象馆', color: '#a5a9f0' },
  art_museum: { label: '艺术馆', color: '#dfa6d5' },
  sports: { label: '运动场所', color: '#9bd07f' },
  teaching: { label: '教学区', color: '#89b9ed' },
  library: { label: '书房与图书馆', color: '#baace8' },
  residential: { label: '生活区', color: '#e5b58e' },
  dining: { label: '食堂', color: '#edaa72' },
  pavilion: { label: '亭台', color: '#e0c28b' },
  lake: { label: '湖光水色', color: '#7cced9' },
  garden: { label: '园林', color: '#8bc89a' },
  bridge: { label: '桥梁', color: '#91c3c6' },
  stairs: { label: '楼梯', color: '#bac4ce' },
  other: { label: '其他地标', color: '#a5adbb' },
};

type Category = keyof typeof CATEGORIES;
export const CATEGORY_ORDER = Object.keys(CATEGORIES) as Category[];

function hasOwnKey<T extends object>(record: T, key: string): key is keyof T & string {
  return Object.prototype.hasOwnProperty.call(record, key);
}

export function getCategoryKey(category: string): Category {
  return hasOwnKey(CATEGORIES, category) ? category : 'other';
}

export function getCategoryLabel(category: string): string {
  return CATEGORIES[getCategoryKey(category)].label;
}

export function getCategoryColor(category: Category): string {
  return CATEGORIES[category].color;
}

export function getZoneLabel(zone: string): string {
  return hasOwnKey(ZONE_LABELS, zone) ? ZONE_LABELS[zone] : '校园片区';
}

export function getZoneMarker(zone: string): { label: string; color: string } {
  return hasOwnKey(ZONE_SHORT_LABELS, zone)
    ? { label: ZONE_SHORT_LABELS[zone], color: ZONE_COLORS[zone] }
    : { label: '其他片区', color: '#a5adbb' };
}
