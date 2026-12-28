/**
 * 把 three 自带的本地 Draco 解码器复制到 public/draco/，
 * 供 DRACOLoader 按 Vite 的部署基路径加载本地解码器。
 */
import { cpSync, existsSync, mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '..');
const src = join(root, 'node_modules', 'three', 'examples', 'jsm', 'libs', 'draco', 'gltf');
const dest = join(root, 'public', 'draco');

const FILES = ['draco_decoder.js', 'draco_decoder.wasm', 'draco_wasm_wrapper.js'];

if (!existsSync(src)) {
  console.error(`[copy-draco] 找不到 three 的 Draco 解码器目录: ${src}`);
  process.exit(1);
}

mkdirSync(dest, { recursive: true });

let copied = 0;
for (const file of FILES) {
  const from = join(src, file);
  const to = join(dest, file);
  if (!existsSync(from)) {
    console.error(`[copy-draco] 缺少文件: ${from}`);
    process.exit(1);
  }
  cpSync(from, to, { force: true });
  copied += 1;
}

console.log(`[copy-draco] 已就绪 public/draco/ (${copied} 个文件)`);
