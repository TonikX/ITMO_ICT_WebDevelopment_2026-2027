import { defineStore } from 'pinia'
import apiClient from '../api/client.js'

const tokenKey = 'busParkToken'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem(tokenKey) ?? '',
    user: null,
    restoreError: '',
  }),
  getters: {
    isAuthenticated(state) {
      return Boolean(state.token && state.user)
    },
  },
  actions: {
    updateUser(user) {
      this.user = user
      this.restoreError = ''
    },
    async loadCurrentUser() {
      const requestToken = this.token
      const response = await apiClient.get('/auth/users/me/')

      if (requestToken === this.token) {
        this.updateUser(response.data)
      }

      return response.data
    },
    async login(username, password) {
      const response = await apiClient.post('/auth/token/login/', { username, password })

      this.token = response.data.auth_token
      this.user = null

      try {
        await this.loadCurrentUser()
        localStorage.setItem(tokenKey, this.token)
      } catch (error) {
        this.clearSession()
        throw error
      }
    },
    async restoreSession() {
      if (!this.token || this.isAuthenticated) {
        return
      }

      const requestToken = this.token
      try {
        await this.loadCurrentUser()
      } catch (error) {
        if (requestToken === this.token) {
          this.restoreError = error.userMessage
        }
      }
    },
    clearSession() {
      this.token = ''
      this.user = null
      this.restoreError = ''
      localStorage.removeItem(tokenKey)
    },
  },
})
