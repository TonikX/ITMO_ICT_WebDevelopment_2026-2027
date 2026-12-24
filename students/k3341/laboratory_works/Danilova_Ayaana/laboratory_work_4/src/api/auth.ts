import { http } from './http'
import type { Credentials, ProfileFields, UserProfile } from '@/types/api'

export async function register(credentials: Credentials): Promise<void> {
  await http.post('/auth/users/', credentials)
}
export async function login(credentials: Credentials): Promise<{ auth_token: string }> {
  return (await http.post<{ auth_token: string }>('/auth/token/login/', credentials)).data
}
export async function logout(): Promise<void> {
  await http.post('/auth/token/logout/')
}
export async function getProfile(): Promise<UserProfile> {
  return (await http.get<UserProfile>('/auth/users/me/')).data
}
export async function updateProfile(fields: ProfileFields): Promise<UserProfile> {
  return (await http.patch<UserProfile>('/auth/users/me/', fields)).data
}
