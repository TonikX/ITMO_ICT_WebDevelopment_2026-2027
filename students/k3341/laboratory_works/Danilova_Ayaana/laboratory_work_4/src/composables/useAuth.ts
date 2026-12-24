import { readonly, ref } from 'vue'
import * as auth from '@/api/auth'
import { AUTH_TOKEN_KEY } from '@/api/http'
import type { Credentials, ProfileFields, UserProfile } from '@/types/api'

const token = ref(localStorage.getItem(AUTH_TOKEN_KEY))
const user = ref<UserProfile | null>(null)

export function clearSession(): void {
  localStorage.removeItem(AUTH_TOKEN_KEY)
  token.value = null
  user.value = null
}

async function signIn(credentials: Credentials): Promise<void> {
  const result = await auth.login(credentials)
  localStorage.setItem(AUTH_TOKEN_KEY, result.auth_token)
  token.value = result.auth_token
  user.value = null
}

async function signOut(): Promise<void> {
  await auth.logout()
  clearSession()
}

async function loadProfile(): Promise<UserProfile> {
  const profile = await auth.getProfile()
  user.value = profile
  return profile
}

async function saveProfile(fields: ProfileFields): Promise<UserProfile> {
  const profile = await auth.updateProfile(fields)
  user.value = profile
  return profile
}

interface AuthState {
  token: Readonly<typeof token>
  user: Readonly<typeof user>
  signIn: typeof signIn
  signOut: typeof signOut
  loadProfile: typeof loadProfile
  saveProfile: typeof saveProfile
}

export function useAuth(): AuthState {
  return { token: readonly(token), user: readonly(user), signIn, signOut, loadProfile, saveProfile }
}
