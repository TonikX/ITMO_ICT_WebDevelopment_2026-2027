import api from '@/api/http'

export type UserRole = 'Admin' | 'Staff'
export interface ManagedUser {
  id: number
  username: string
  email: string
  first_name: string
  last_name: string
  is_active: boolean
  role: UserRole | 'Unassigned'
  date_joined?: string
}
export interface UserPayload {
  username?: string
  email: string
  first_name: string
  last_name: string
  role: UserRole
  is_active: boolean
  password?: string
}

export const adminUsersApi = {
  async list(): Promise<ManagedUser[]> {
    const { data } = await api.get<ManagedUser[] | { results: ManagedUser[] }>('/api/users/')
    return Array.isArray(data) ? data : data.results
  },
  async create(payload: UserPayload): Promise<ManagedUser> {
    const { data } = await api.post<ManagedUser>('/api/users/', payload)
    return data
  },
  async update(id: number, payload: Partial<UserPayload>): Promise<ManagedUser> {
    const { data } = await api.patch<ManagedUser>(`/api/users/${id}/`, payload)
    return data
  },
  async remove(id: number): Promise<void> {
    await api.delete(`/api/users/${id}/`)
  },
}
