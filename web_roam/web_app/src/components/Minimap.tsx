import { X } from 'lucide-react';
import { useEffect, useMemo, useRef, useState } from 'react';
import { resolveAssetUrl } from '../engine/assetUrl';
import { useIsMobile } from '../hooks/useIsMobile';
import { useAppStore } from '../store/useAppStore';
import type { Landmark, Pose2D } from '../types';

const DESKTOP_WIDTH = 150;
const DESKTOP_HEIGHT = 186;
const MOBILE_WIDTH = 120;
const MOBILE_HEIGHT = 148;
const UPDATE_INTERVAL_MS = 60;
const MOVE_THRESHOLD_SQUARED = 0.5 ** 2;
const YAW_THRESHOLD = Math.PI / 360;
const ZONE_COLORS: Record<string, string> = {
  zone_01_heritage_core: '#d9634f',
  zone_02_campus_modern: '#58b08a',
  zone_03_foliage: '#7fbf6a',
};

/** 右下角 2D 校园俯视小地图：地标点 + 实时玩家位置与朝向扇形，点击地标一键传送 */
export function Minimap() {
  const isMobile = useIsMobile();
  const showMobileMap = useAppStore((state) => state.showMobileMap);
  const toggleMobileMap = useAppStore((state) => state.toggleMobileMap);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const bounds = useAppStore((state) => state.worldBounds);
  const landmarks = useAppStore((state) => state.landmarks);
  const engine = useAppStore((state) => state.engine);
  const selectedId = useAppStore((state) => state.selectedLandmark?.id ?? null);
  const [mapImage, setMapImage] = useState<HTMLImageElement | null>(null);

  const width = isMobile ? MOBILE_WIDTH : DESKTOP_WIDTH;
  const height = isMobile ? MOBILE_HEIGHT : DESKTOP_HEIGHT;
  const mapVisible = !isMobile || showMobileMap;
  const loadMap = mapVisible && bounds !== null;

  useEffect(() => {
    if (!loadMap || mapImage) return;
    const image = new Image();
    image.onload = () => setMapImage(image);
    image.src = resolveAssetUrl('assets/minimap_bg.png');
    return () => {
      image.onload = null;
    };
  }, [loadMap, mapImage]);

  const projection = useMemo(() => {
    if (!bounds) return null;
    const minX = bounds.min[0];
    const minZ = bounds.min[2];
    const sizeX = bounds.max[0] - bounds.min[0];
    const sizeZ = bounds.max[2] - bounds.min[2];
    if (sizeX <= 0 || sizeZ <= 0) return null;
    const scaleX = width / sizeX;
    const scaleZ = height / sizeZ;
    return {
      toX: (x: number) => (x - minX) * scaleX,
      toY: (z: number) => (z - minZ) * scaleZ,
      heading: (yaw: number) => Math.atan2(-Math.cos(yaw) * scaleZ, -Math.sin(yaw) * scaleX),
    };
  }, [bounds, width, height]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!mapVisible || !canvas || !projection) return;
    const context = canvas.getContext('2d');
    const background = document.createElement('canvas');
    const mapContext = background.getContext('2d');
    if (!context || !mapContext) return;

    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    background.width = canvas.width = Math.round(width * dpr);
    background.height = canvas.height = Math.round(height * dpr);
    const pixelScaleX = canvas.width / width;
    const pixelScaleY = canvas.height / height;
    mapContext.setTransform(pixelScaleX, 0, 0, pixelScaleY, 0, 0);

    // PNG 四边和地标共用 world_bounds，无留白或裁切。
    if (mapImage) mapContext.drawImage(mapImage, 0, 0, width, height);
    mapContext.fillStyle = mapImage ? 'rgba(10, 16, 28, 0.36)' : '#111a29';
    mapContext.fillRect(0, 0, width, height);
    if (!mapImage) {
      mapContext.strokeStyle = 'rgba(230, 207, 156, 0.12)';
      mapContext.lineWidth = 1;
      mapContext.beginPath();
      for (let x = 16.5; x < width; x += 16) {
        mapContext.moveTo(x, 0);
        mapContext.lineTo(x, height);
      }
      for (let y = 16.5; y < height; y += 16) {
        mapContext.moveTo(0, y);
        mapContext.lineTo(width, y);
      }
      mapContext.stroke();
    }
    mapContext.strokeStyle = 'rgba(201, 162, 90, 0.45)';
    mapContext.lineWidth = 1;
    mapContext.strokeRect(0.5, 0.5, width - 1, height - 1);

    // 中轴线（牌坊 → 逸仙堂）
    const gate = landmarks.find((item) => item.id === 'gate_paifang');
    const hall = landmarks.find((item) => item.id === 'yixiantang');
    if (!mapImage && gate && hall) {
      mapContext.strokeStyle = 'rgba(230, 207, 156, 0.35)';
      mapContext.setLineDash([3, 3]);
      mapContext.beginPath();
      mapContext.moveTo(projection.toX(gate.position[0]), projection.toY(gate.position[2]));
      mapContext.lineTo(projection.toX(hall.position[0]), projection.toY(hall.position[2]));
      mapContext.stroke();
      mapContext.setLineDash([]);
    }

    for (const landmark of landmarks) {
      const x = projection.toX(landmark.position[0]);
      const y = projection.toY(landmark.position[2]);
      const isSelected = landmark.id === selectedId;
      mapContext.beginPath();
      mapContext.arc(x, y, isSelected ? 4 : 2.4, 0, Math.PI * 2);
      mapContext.fillStyle = ZONE_COLORS[landmark.zone] ?? '#e6cf9c';
      mapContext.fill();
      mapContext.strokeStyle = 'rgba(10, 16, 28, 0.92)';
      mapContext.lineWidth = 1;
      mapContext.stroke();
      if (isSelected) {
        mapContext.strokeStyle = '#f6efe2';
        mapContext.lineWidth = 1.2;
        mapContext.beginPath();
        mapContext.arc(x, y, 6.5, 0, Math.PI * 2);
        mapContext.stroke();
      }
    }

    mapContext.fillStyle = '#f6efe2';
    mapContext.strokeStyle = '#111a29';
    mapContext.font = '10px serif';
    mapContext.textAlign = 'center';
    mapContext.lineWidth = 2;
    mapContext.strokeText('北', width / 2, 12);
    mapContext.fillText('北', width / 2, 12);

    let lastPose: Pose2D | null | undefined;
    const draw = () => {
      const pose = engine?.getPose() ?? null;
      if (lastPose === null && pose === null) return;
      if (lastPose && pose) {
        const dx = pose.x - lastPose.x;
        const dz = pose.z - lastPose.z;
        const yaw = Math.abs(pose.yaw - lastPose.yaw) % (Math.PI * 2);
        if (dx * dx + dz * dz < MOVE_THRESHOLD_SQUARED &&
            Math.min(yaw, Math.PI * 2 - yaw) < YAW_THRESHOLD) return;
      }
      lastPose = pose;

      context.setTransform(1, 0, 0, 1, 0, 0);
      context.clearRect(0, 0, canvas.width, canvas.height);
      context.drawImage(background, 0, 0);
      context.setTransform(pixelScaleX, 0, 0, pixelScaleY, 0, 0);

      // 玩家位置与朝向扇形
      if (pose) {
        const px = Math.min(Math.max(projection.toX(pose.x), 0), width);
        const py = Math.min(Math.max(projection.toY(pose.z), 0), height);
        const angle = projection.heading(pose.yaw);

        context.fillStyle = 'rgba(255, 214, 130, 0.28)';
        context.beginPath();
        context.moveTo(px, py);
        context.arc(px, py, 18, angle - 0.5, angle + 0.5);
        context.closePath();
        context.fill();

        context.fillStyle = '#ffd682';
        context.save();
        context.translate(px, py);
        context.rotate(angle);
        context.beginPath();
        context.moveTo(6, 0);
        context.lineTo(-4, 3.5);
        context.lineTo(-2, 0);
        context.lineTo(-4, -3.5);
        context.closePath();
        context.fill();
        context.strokeStyle = 'rgba(20, 26, 36, 0.9)';
        context.lineWidth = 1;
        context.stroke();
        context.restore();
      }
    };

    draw();
    if (!engine) return;
    const timer = window.setInterval(draw, UPDATE_INTERVAL_MS);
    return () => window.clearInterval(timer);
  }, [projection, landmarks, engine, selectedId, width, height, mapVisible, mapImage]);

  const handleClick = (event: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas || !projection) return;

    const rect = canvas.getBoundingClientRect();
    const clickX = ((event.clientX - rect.left) / rect.width) * width;
    const clickY = ((event.clientY - rect.top) / rect.height) * height;

    let nearest: Landmark | null = null;
    let nearestDistance = Number.POSITIVE_INFINITY;
    for (const landmark of landmarks) {
      const dx = projection.toX(landmark.position[0]) - clickX;
      const dy = projection.toY(landmark.position[2]) - clickY;
      const distance = Math.hypot(dx, dy);
      if (distance < nearestDistance) {
        nearestDistance = distance;
        nearest = landmark;
      }
    }

    if (nearest && nearestDistance <= 16) {
      const store = useAppStore.getState();
      store.selectLandmark(nearest);
      if (isMobile) store.setMobileSheet('detail');
    }
  };

  if (!bounds) return null;
  if (!mapVisible) return null;

  if (isMobile) {
    return (
      <div
        className="glass-panel jz-touch-none fixed z-30 overflow-hidden rounded-xl p-1"
        style={{
          right: 'calc(env(safe-area-inset-right, 0px) + 16px)',
          bottom: 'calc(env(safe-area-inset-bottom, 0px) + 132px)',
        }}
      >
        <button
          type="button"
          onClick={toggleMobileMap}
          aria-label="关闭小地图"
          className="absolute right-1.5 top-1.5 z-10 rounded-full bg-slate-950/75 p-1 text-jz-goldlight"
        >
          <X className="h-3 w-3" />
        </button>
        <canvas
          ref={canvasRef}
          onClick={handleClick}
          style={{ width, height }}
          className="cursor-pointer rounded-lg"
          title="点击地标点可一键飞抵 / 传送"
        />
      </div>
    );
  }

  return (
    <div className="glass-panel fixed bottom-20 right-3 z-20 overflow-hidden rounded-xl p-1 sm:bottom-24 sm:right-4">
      <canvas
        ref={canvasRef}
        onClick={handleClick}
        style={{ width, height }}
        className="cursor-pointer rounded-lg"
        title="点击地标点可一键飞抵 / 传送"
      />
    </div>
  );
}
