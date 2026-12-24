import { reactive } from 'vue'
import { http } from '@/api/http'
import { AUTH } from '@/config'

export const auth = reactive({
  token: localStorage.getItem('token') || '',
  user: null,

  get isAuthed() { return !!this.token },
  get isAdmin() { return !!(this.user && (this.user.is_staff || this.user.is_superuser)) },

  async login(username, password) {
    const { data } = await http.post(AUTH.login, { username, password })
    this.token = data.auth_token
    localStorage.setItem('token', this.token)
    await this.fetchMe()
  },

  async register(payload) {
    await http.post(AUTH.register, payload)
  },

  async fetchMe() {
    const { data } = await http.get(AUTH.me)
    this.user = data
    return data
  },

  async updateMe(payload) {
    const { data } = await http.patch(AUTH.me, payload)
    this.user = data
    return data
  },

  async logout() {
    try { await http.post(AUTH.logout) } catch (_) {}
    this.token = ''
    this.user = null
    localStorage.removeItem('token')
  },
})