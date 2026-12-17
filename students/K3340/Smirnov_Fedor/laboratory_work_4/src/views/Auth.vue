<template>
  <v-card class="mx-auto mt-sm-12 pa-2" max-width="420" elevation="2">
    <v-card-text>
      <h1 class="text-h5 mb-6">{{ register ? 'Регистрация' : 'Вход в диспетчерскую' }}</h1>
      <form @submit.prevent="submit">
        <v-text-field v-model.trim="username" label="Логин" autocomplete="username" required class="mb-5" />
        <v-text-field v-if="register" v-model.trim="email" label="Электронная почта"
                      type="email" autocomplete="email" required class="mb-5" />
        <v-text-field v-model="password" label="Пароль" type="password"
                      :autocomplete="register ? 'new-password' : 'current-password'" required />
        <v-alert v-if="error" type="error" class="mt-4">{{ error }}</v-alert>
        <v-btn type="submit" class="mt-6" color="primary" size="large" block :disabled="saving">
          {{ register ? 'Зарегистрироваться' : 'Войти' }}
        </v-btn>
      </form>
      <v-btn v-if="register" to="/login" variant="text" color="primary" block class="mt-2">Войти</v-btn>
      <v-btn v-else to="/register" variant="text" color="primary" block class="mt-2">Зарегистрироваться</v-btn>
    </v-card-text>
  </v-card>
</template>

<script>
import { api, errorMessage } from '@/api'

export default {
  props: { register: Boolean },
  emits: ['login'],
  data() {
    return { username: '', email: '', password: '', saving: false, error: '' }
  },
  methods: {
    async submit() {
      this.error = ''
      this.saving = true
      const credentials = { username: this.username, password: this.password }
      try {
        if (this.register) {
          await api.post('/auth/users/', { ...credentials, email: this.email })
          this.$router.push('/login')
        } else {
          const { data } = await api.post('/auth/token/login/', credentials)
          sessionStorage.setItem('fleetToken', data.auth_token)
          this.$emit('login')
          this.$router.replace('/shifts')
        }
      } catch (error) {
        this.error = errorMessage(error)
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
