/**
 * Pinia-хранилище глобальных всплывающих уведомлений (v-snackbar в App.vue).
 */
import { defineStore } from 'pinia'
import { extractErrorMessage } from '../api/client'

export const useNotifyStore = defineStore('notify', {
  state: () => ({
    visible: false,
    text: '',
    color: 'success',
    timeout: 4500,
  }),

  actions: {
    show(text, color = 'success') {
      this.text = String(text)
      this.color = color
      this.visible = true
    },

    success(text) {
      this.show(text, 'success')
    },

    error(errOrText) {
      const message =
        typeof errOrText === 'string'
          ? errOrText
          : extractErrorMessage(errOrText)
      this.show(message, 'error')
    },
  },
})
