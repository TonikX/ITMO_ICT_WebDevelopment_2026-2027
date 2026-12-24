<template>
  <v-card class="panel pa-6">
    <h1>{{ register ? 'Регистрация' : 'Вход' }}</h1>
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <form @submit.prevent="submit">
      <v-text-field v-model.trim="username" label="Логин" autocomplete="username" required />
      <v-text-field v-if="register" v-model.trim="email" label="Электронная почта"
                    type="email" autocomplete="email" maxlength="254" required />
      <v-text-field v-model="password" label="Пароль" type="password" required
                    :autocomplete="register ? 'new-password' : 'current-password'" />
      <v-btn block type="submit" color="primary" :loading="saving">
        {{ register ? 'Создать аккаунт' : 'Войти' }}
      </v-btn>
    </form>
    <v-btn class="mt-3" block variant="text"
           :to="{ path: register ? '/login' : '/register', query: $route.query }">
      {{ register ? 'Уже есть аккаунт? Войти' : 'Зарегистрироваться' }}
    </v-btn>
  </v-card>
</template>

<script>
import api, { errorText } from '@/api'

export default {
  props: { register: Boolean },
  data() {
    return { username: '', email: '', password: '', saving: false, error: '', created: false }
  },
  methods: {
    async submit() {
      if (this.saving) return
      this.saving = true
      this.error = ''
      const credentials = { username: this.username, password: this.password }
      try {
        if (this.register && !this.created) {
          await api.post('auth/users/', { ...credentials, email: this.email })
          this.created = true
        }
        const response = await api.post('auth/token/login/', credentials)
        localStorage.setItem('token', response.data.auth_token)
        this.$router.replace(this.$route.query.next || '/profile')
      } catch (e) {
        this.error = this.created ? 'Аккаунт создан. Перейдите ко входу.' : errorText(e)
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
