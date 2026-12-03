import { defineStore } from 'pinia'
import { authApi, extractApiError } from '@/api/client'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('airport_auth_token') || '',
    user: null,
    loading: false
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token)
  },
  actions: {
    async fetchMe() {
      if (!this.token) {
        this.user = null
        return null
      }
      try {
        const { data } = await authApi.getMe()
        this.user = data
        return data
      } catch (err) {
        this.token = ''
        this.user = null
        localStorage.removeItem('airport_auth_token')
        return null
      }
    },
    async login(credentials) {
      this.loading = true
      try {
        const { data } = await authApi.login(credentials)
        this.token = data.auth_token
        localStorage.setItem('airport_auth_token', this.token)
        await this.fetchMe()
      } catch (err) {
        throw new Error(extractApiError(err, 'Неверный логин или пароль'))
      } finally {
        this.loading = false
      }
    },
    async register(payload) {
      this.loading = true
      try {
        await authApi.register(payload)
        await this.login({
          username: payload.username,
          password: payload.password
        })
      } catch (err) {
        throw new Error(extractApiError(err, 'Не удалось зарегистрироваться'))
      } finally {
        this.loading = false
      }
    },
    async updateProfile(payload) {
      this.loading = true
      try {
        const { data } = await authApi.updateMe(payload)
        this.user = data
        return data
      } catch (err) {
        throw new Error(extractApiError(err, 'Ошибка обновления профиля'))
      } finally {
        this.loading = false
      }
    },
    async changePassword(payload) {
      this.loading = true
      try {
        await authApi.setPassword(payload)
      } catch (err) {
        throw new Error(extractApiError(err, 'Ошибка смены пароля'))
      } finally {
        this.loading = false
      }
    },
    async logout() {
      try {
        if (this.token) {
          await authApi.logout()
        }
      } catch {
        // Игнорируем ошибку, если токен уже невалиден
      } finally {
        this.token = ''
        this.user = null
        localStorage.removeItem('airport_auth_token')
      }
    }
  }
})
