import { defineStore } from 'pinia'
import { ref } from 'vue'
import { errorMessage } from '@/api/errors'

/** Всплывающие уведомления (v-snackbar в App.vue) */
export const useNotifyStore = defineStore('notify', () => {
  const show = ref(false)
  const text = ref('')
  const color = ref('success')

  function success(message) {
    text.value = message
    color.value = 'success'
    show.value = true
  }

  function error(errOrMessage) {
    text.value = typeof errOrMessage === 'string' ? errOrMessage : errorMessage(errOrMessage)
    color.value = 'error'
    show.value = true
  }

  return { show, text, color, success, error }
})
