import { shallowRef, ref, type Ref, type ShallowRef } from 'vue'
import { asApiError } from '@/api/http'
import type { ApiError } from '@/types/api'

interface RequestState<T> {
  data: ShallowRef<T | undefined>
  loading: Ref<boolean>
  error: ShallowRef<ApiError | null>
  run(request: () => Promise<T>): Promise<void>
}

export function useRequest<T>(): RequestState<T> {
  const data = shallowRef<T>()
  const loading = ref(false)
  const error = shallowRef<ApiError | null>(null)
  let requestId = 0

  async function run(request: () => Promise<T>): Promise<void> {
    const id = ++requestId
    loading.value = true
    error.value = null
    data.value = undefined
    try {
      const result = await request()
      if (id === requestId) data.value = result
    } catch (problem) {
      if (id === requestId) error.value = asApiError(problem)
    } finally {
      if (id === requestId) loading.value = false
    }
  }

  return { data, loading, error, run }
}
