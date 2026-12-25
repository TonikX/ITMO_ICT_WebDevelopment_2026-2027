import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
export default defineConfig({
  plugins: [vue()],
  build: {
    rollupOptions: {
      input: [
        'index.html',
        'practical_works/practice_4_1/index.html',
        'practical_works/practice_4_2/index.html',
      ],
    },
  },
})
