import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  base: './',
  plugins: [react()],
  server: {
    // 监听所有网卡，方便手机连同一 Wi-Fi 通过局域网 IP 真机访问
    host: true,
    port: 5173,
    strictPort: false,
  },
  preview: {
    host: '127.0.0.1',
    port: 4173,
    strictPort: false,
  },
  build: {
    target: 'es2020',
    chunkSizeWarningLimit: 4096,
    assetsInlineLimit: 0,
  },
});
