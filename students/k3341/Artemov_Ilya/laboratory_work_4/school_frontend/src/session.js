import { ref } from 'vue'

const tokenKey = 'school-lab4-token'
export const token = ref(sessionStorage.getItem(tokenKey))

export function setToken(value) {
  token.value = value
  if (value) sessionStorage.setItem(tokenKey, value)
  else sessionStorage.removeItem(tokenKey)
}

export const loginNotice = ref('')
