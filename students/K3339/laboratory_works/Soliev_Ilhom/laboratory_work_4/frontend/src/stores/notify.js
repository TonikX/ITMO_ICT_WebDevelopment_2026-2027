import { reactive } from 'vue'

// Общее всплывающее уведомление (v-snackbar в App.vue).
export const snackbar = reactive({ show: false, text: '', color: 'success' })

export function notify(text, color = 'success') {
  snackbar.text = text
  snackbar.color = color
  snackbar.show = true
}
