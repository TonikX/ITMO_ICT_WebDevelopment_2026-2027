import { computed, ref } from 'vue'

const TOKEN_KEY = 'hotel_token'
const token = ref(localStorage.getItem(TOKEN_KEY))

export function saveToken(value) {
  localStorage.setItem(TOKEN_KEY, value)
  token.value = value
}

export function getToken() {
  return token.value
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY)
  token.value = null
}

export const isAuthenticated = computed(() => Boolean(token.value))
