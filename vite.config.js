import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';
export default defineConfig(({ mode }) => ({
  base: './',
  plugins: mode === 'unico' ? [viteSingleFile()] : [],
  build: { outDir: mode === 'unico' ? 'dist-single' : 'dist', chunkSizeWarningLimit: 3000, assetsInlineLimit: 1e8 },
}));
