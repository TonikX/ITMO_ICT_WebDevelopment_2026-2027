import { defineStore } from 'pinia'
import { authApi, type RegisterPayload } from '@/api/auth'
import type { User } from '@/types/auth'

const TOKEN_KEY = 'zoo_auth_token'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem(TOKEN_KEY) as string | null,
    user: null as User | null,
    initialized: false,
    loading: false,
  }),

  getters: {
    isAuthenticated: (state): boolean => Boolean(state.token && state.user),
  },

  actions: {
    async initialize(): Promise<void> {
      if (this.initialized) return
      this.loading = true
      try {
        if (this.token) {
          this.user = await authApi.me()
        }
      } catch {
        this.clearSession()
      } finally {
        this.initialized = true
        this.loading = false
      }
    },

    async login(username: string, password: string): Promise<void> {
      this.loading = true
      try {
        const token = await authApi.login(username, password)
        this.token = token
        localStorage.setItem(TOKEN_KEY, token)
        this.user = await authApi.me()
      } catch (error) {
        this.clearSession()
        throw error
      } finally {
        this.loading = false
      }
    },

    async register(payload: RegisterPayload): Promise<void> {
      this.loading = true
      try {
        await authApi.register(payload)
      } finally {
        this.loading = false
      }
    },

    async logout(): Promise<void> {
      try {
        if (this.token) await authApi.logout()
      } catch {
        // Локальная сессия очищается даже при ошибке сервера.
      } finally {
        this.clearSession()
      }
    },

    clearSession(): void {
      this.token = null
      this.user = null
      localStorage.removeItem(TOKEN_KEY)
    },
  },
})
