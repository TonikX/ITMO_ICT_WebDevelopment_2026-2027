import { defineStore } from 'pinia'

export const useNotificationStore = defineStore('notification', {
  state: () => ({
    visible: false,
    message: '',
    color: 'success',
  }),
  actions: {
    showSuccess(message) {
      this.message = message
      this.color = 'success'
      this.visible = true
    },
    showError(message) {
      this.message = message
      this.color = 'error'
      this.visible = true
    },
    close() {
      this.visible = false
    },
  },
})
