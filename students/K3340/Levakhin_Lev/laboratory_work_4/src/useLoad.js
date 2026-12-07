import { onMounted, ref } from 'vue'

export function useLoad(fetchData) {
  const data = ref(null)
  const error = ref('')
  const loading = ref(true)

  async function reload() {
    loading.value = true
    error.value = ''
    try {
      data.value = await fetchData()
    } catch (failure) {
      error.value = failure.message
    } finally {
      loading.value = false
    }
  }

  onMounted(reload)
  return { data, error, loading, reload }
}
