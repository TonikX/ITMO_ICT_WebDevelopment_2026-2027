import api from './http'
import type { User } from '@/types/auth'

interface LoginResponse {
  auth_token: string
}

export interface RegisterPayload {
  username: string
  email: string
  password: string
}

export const authApi = {
  async login(username: string, password: string): Promise<string> {
    const { data } = await api.post<LoginResponse>('/auth/token/login/', {
      username,
      password,
    })
    return data.auth_token
  },

  async register(payload: RegisterPayload): Promise<void> {
    await api.post('/auth/users/', payload)
  },

  async me(): Promise<User> {
    const { data } = await api.get<User>('/auth/users/me/')
    return data
  },

  async logout(): Promise<void> {
    await api.post('/auth/token/logout/')
  },
}
