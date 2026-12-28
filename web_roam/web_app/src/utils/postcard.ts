import { TIME_OF_DAY_PRESETS } from '../engine/timeOfDay';
import type { TimeOfDayKey } from '../types';

const WIDTH = 1600;
const HEIGHT = 1120;
const PHOTO = { x: 70, y: 70, w: WIDTH - 140, h: 800 };
const KAI_FONT = '"STKaiti","KaiTi","Kaiti SC","Noto Serif SC","Songti SC","SimSun",serif';
const SANS_FONT = '"PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';

function roundRectPath(
  context: CanvasRenderingContext2D,
  x: number,
  y: number,
  width: number,
  height: number,
  radius: number,
): void {
  context.beginPath();
  context.moveTo(x + radius, y);
  context.arcTo(x + width, y, x + width, y + height, radius);
  context.arcTo(x + width, y + height, x, y + height, radius);
  context.arcTo(x, y + height, x, y, radius);
  context.arcTo(x, y, x + width, y, radius);
  context.closePath();
}

function drawSeal(context: CanvasRenderingContext2D, x: number, y: number, size: number): void {
  context.save();
  context.translate(x + size / 2, y + size / 2);
  context.rotate(-0.08);

  context.fillStyle = '#a32a1e';
  roundRectPath(context, -size / 2, -size / 2, size, size, 10);
  context.fill();

  context.strokeStyle = 'rgba(248, 241, 227, 0.9)';
  context.lineWidth = 3;
  context.strokeRect(-size / 2 + 8, -size / 2 + 8, size - 16, size - 16);

  context.fillStyle = '#f8f1e3';
  context.font = `600 ${Math.round(size * 0.34)}px ${KAI_FONT}`;
  context.textAlign = 'center';
  context.textBaseline = 'middle';

  // 传统印章读法：右列自上而下，再左列
  const layout: [string, number, number][] = [
    ['翠', 0.22, -0.22],
    ['亨', 0.22, 0.22],
    ['記', -0.22, -0.22],
    ['憶', -0.22, 0.22],
  ];
  for (const [char, dx, dy] of layout) {
    context.fillText(char, dx * size, dy * size);
  }

  context.restore();
}

/** 在 Canvas 上合成「中山纪念中学 · 翠亨记忆 1934」复古国风明信片 */
export function drawPostcard(
  canvas: HTMLCanvasElement,
  image: HTMLImageElement,
  timeOfDay: TimeOfDayKey,
): void {
  canvas.width = WIDTH;
  canvas.height = HEIGHT;
  const context = canvas.getContext('2d');
  if (!context) return;

  const preset = TIME_OF_DAY_PRESETS[timeOfDay];
  const now = new Date();
  const date = `${now.getFullYear()}.${String(now.getMonth() + 1).padStart(2, '0')}.${String(
    now.getDate(),
  ).padStart(2, '0')}`;

  // 宣纸底
  const paper = context.createLinearGradient(0, 0, WIDTH, HEIGHT);
  paper.addColorStop(0, '#f9f2e4');
  paper.addColorStop(1, '#eee2cc');
  context.fillStyle = paper;
  context.fillRect(0, 0, WIDTH, HEIGHT);

  context.strokeStyle = 'rgba(143, 47, 34, 0.55)';
  context.lineWidth = 3;
  context.strokeRect(28, 28, WIDTH - 56, HEIGHT - 56);
  context.strokeStyle = 'rgba(201, 162, 90, 0.85)';
  context.lineWidth = 1;
  context.strokeRect(38, 38, WIDTH - 76, HEIGHT - 76);

  // 照片（cover 裁切）
  context.save();
  context.beginPath();
  context.rect(PHOTO.x, PHOTO.y, PHOTO.w, PHOTO.h);
  context.clip();
  const scale = Math.max(PHOTO.w / image.width, PHOTO.h / image.height);
  const drawWidth = image.width * scale;
  const drawHeight = image.height * scale;
  context.drawImage(
    image,
    PHOTO.x + (PHOTO.w - drawWidth) / 2,
    PHOTO.y + (PHOTO.h - drawHeight) / 2,
    drawWidth,
    drawHeight,
  );
  context.restore();

  context.strokeStyle = 'rgba(20, 26, 36, 0.85)';
  context.lineWidth = 2;
  context.strokeRect(PHOTO.x, PHOTO.y, PHOTO.w, PHOTO.h);

  // 照片右下角时段水印
  context.textAlign = 'right';
  context.textBaseline = 'alphabetic';
  context.font = `500 24px ${SANS_FONT}`;
  context.fillStyle = 'rgba(255, 255, 255, 0.88)';
  context.shadowColor = 'rgba(0, 0, 0, 0.55)';
  context.shadowBlur = 6;
  context.fillText(`翠亨 · ${preset.label}`, PHOTO.x + PHOTO.w - 18, PHOTO.y + PHOTO.h - 20);
  context.shadowBlur = 0;

  // 标题与副标题
  const textTop = PHOTO.y + PHOTO.h;
  context.textAlign = 'left';
  context.fillStyle = '#3a1f18';
  context.font = `600 62px ${KAI_FONT}`;
  context.fillText('中山纪念中学 · 翠亨记忆 1934', PHOTO.x, textTop + 108);

  context.font = `400 28px ${SANS_FONT}`;
  context.fillStyle = 'rgba(58, 31, 24, 0.78)';
  context.fillText(`${preset.label} · ${preset.subtitle}`, PHOTO.x, textTop + 158);

  context.textAlign = 'right';
  context.fillStyle = 'rgba(58, 31, 24, 0.6)';
  context.fillText(`摄于 ${date}`, WIDTH - PHOTO.x - 150, textTop + 158);

  // 朱砂印章
  drawSeal(context, WIDTH - PHOTO.x - 118, textTop + 46, 118);
}
