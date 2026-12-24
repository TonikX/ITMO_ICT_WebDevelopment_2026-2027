import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'node:path'

export default defineConfig({
  plugins: [vue()],
  server: { strictPort: true },
  build: {
    rollupOptions: {
      input: { hotel: resolve('index.html'), practice: resolve('practice/vue/index.html') },
    },
  },
})
