import { defineStore } from 'pinia'
import api from '../api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token'),
  }),

  getters: {
    isAuthenticated: (state) => Boolean(state.token),
  },

  actions: {
    async login(username, password) {
      const response = await api.post('auth/token/login/', {
        username,
        password,
      })

      this.token = response.data.auth_token
      localStorage.setItem('token', this.token)
    },

    async logout() {
      try {
        await api.post('auth/token/logout/')
      } finally {
        this.token = null
        localStorage.removeItem('token')
      }
    },
  },
})
