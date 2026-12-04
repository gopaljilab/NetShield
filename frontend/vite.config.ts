import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    port: 3001,
    host: true,
    strictPort: true,
    watch: {
      ignored: ['**/dist/**', '**/.git/**', '**/research/**', '**/ml/**', '**/tests/**'],
    },
    proxy: {
      '/api': {
        target: process.env.NETSHIELD_PROXY_TARGET || 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
  preview: {
    port: 3001,
    host: true,
    strictPort: true,
    proxy: {
      '/api': {
        target: process.env.NETSHIELD_PROXY_TARGET || 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
});
