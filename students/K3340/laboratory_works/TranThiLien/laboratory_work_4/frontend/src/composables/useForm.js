import { ref } from 'vue'
import { errorMessage, fieldErrors } from '@/api/errors'
import { useNotifyStore } from '@/stores/notify'

/**
 * Состояние формы в диалоге: открыт ли диалог, данные, ошибки полей,
 * индикатор загрузки и отправка запроса.
 */
export function useForm(initial = () => ({})) {
  const notify = useNotifyStore()
  const open = ref(false)
  const data = ref(initial())
  const errors = ref({})
  const error = ref('')
  const loading = ref(false)
  const editingId = ref(null)

  function start(values = {}, id = null) {
    data.value = { ...initial(), ...values }
    errors.value = {}
    error.value = ''
    editingId.value = id
    open.value = true
  }

  /** request — функция, выполняющая запрос; successText — текст уведомления */
  async function submit(request, successText) {
    loading.value = true
    errors.value = {}
    error.value = ''
    try {
      const result = await request(data.value)
      open.value = false
      if (successText) notify.success(successText)
      return result
    } catch (e) {
      errors.value = fieldErrors(e)
      const body = e?.response?.data
      // общие ошибки (detail, non_field_errors) показываем вверху формы
      if (!Object.keys(errors.value).length || body?.detail || body?.non_field_errors) {
        error.value = errorMessage(e)
      }
      return null
    } finally {
      loading.value = false
    }
  }

  return { open, data, errors, error, loading, editingId, start, submit }
}

export const required = (v) => (v !== null && v !== undefined && String(v).trim() !== '') || 'Обязательное поле'
