/**
 * Pinia-хранилище аутентификации и профиля пользователя.
 * Синхронизирует токен Djoser с localStorage и загружает профиль с ролью и билетом.
 */
import { defineStore } from 'pinia'
import {
  getMeApi,
  loginApi,
  logoutApi,
  registerApi,
  setPasswordApi,
  updateMeApi,
} from '../api/library'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('auth_token') || null,
    user: null,
    loading: false,
    initialized: false,
  }),

  getters: {
    isAuthenticated: (state) => Boolean(state.token && state.user),
    isLibrarian: (state) => Boolean(state.user?.is_librarian),
    fullName: (state) => {
      if (!state.user) return ''
      const parts = [
        state.user.last_name,
        state.user.first_name,
        state.user.middle_name,
      ].filter(Boolean)
      return parts.length > 0 ? parts.join(' ') : state.user.username
    },
  },

  actions: {
    clearSession() {
      this.token = null
      this.user = null
      localStorage.removeItem('auth_token')
    },

    /** Восстанавливает сессию при первом открытии приложения по сохранённому токену. */
    async init() {
      if (this.initialized) return
      if (this.token) {
        try {
          await this.fetchMe()
        } catch {
          this.clearSession()
        }
      }
      this.initialized = true
    },

    async fetchMe() {
      const { data } = await getMeApi()
      this.user = data
      return data
    },

    /** Получает токен авторизации и сразу подгружает профиль текущего пользователя. */
    async login(username, password) {
      this.loading = true
      try {
        const { data } = await loginApi({ username, password })
        this.token = data.auth_token
        localStorage.setItem('auth_token', data.auth_token)
        await this.fetchMe()
        this.initialized = true
        return this.user
      } catch (err) {
        this.clearSession()
        throw err
      } finally {
        this.loading = false
      }
    },

    /** Регистрирует новую учётную запись и автоматически выполняет вход. */
    async register(payload) {
      this.loading = true
      try {
        await registerApi(payload)
        await this.login(payload.username, payload.password)
        return this.user
      } finally {
        this.loading = false
      }
    },

    async updateProfile(payload) {
      this.loading = true
      try {
        const { data } = await updateMeApi(payload)
        this.user = data
        return data
      } finally {
        this.loading = false
      }
    },

    async changePassword(current_password, new_password) {
      this.loading = true
      try {
        await setPasswordApi({ current_password, new_password })
      } finally {
        this.loading = false
      }
    },

    /** Инвалидирует токен на сервере (если возможно) и очищает локальную сессию. */
    async logout() {
      try {
        if (this.token) {
          await logoutApi()
        }
      } catch {
        // Игнорируем ошибку сети/инвалидации токена при выходе
      } finally {
        this.clearSession()
      }
    },
  },
})
