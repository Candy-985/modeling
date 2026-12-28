/** 生产环境从入口脚本定位应用根目录，兼容子路径及 Safari 的 Blob Worker。 */
export function resolveAppBaseUrl(): string {
  try {
    if (import.meta.env.PROD) {
      return new URL('../', import.meta.url).href;
    }
    return new URL(import.meta.env.BASE_URL || '/', window.location.href).href;
  } catch {
    return import.meta.env.BASE_URL || './';
  }
}

const appBase = resolveAppBaseUrl();

export function resolveAssetUrl(path: string): string {
  return new URL(path, appBase).href;
}
