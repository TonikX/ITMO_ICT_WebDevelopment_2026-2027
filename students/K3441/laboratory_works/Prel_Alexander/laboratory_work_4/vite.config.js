import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

const macOS = process.platform === 'darwin'

export default defineConfig({
  plugins: [vue()],
  // На macOS отслеживаем файлы ЛР и используем установленные ES-модули напрямую.
  server: { watch: { usePolling: macOS, interval: 500 } },
  optimizeDeps: { noDiscovery: macOS },
})
