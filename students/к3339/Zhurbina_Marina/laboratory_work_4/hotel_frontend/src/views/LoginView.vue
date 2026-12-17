<template>
  <v-container max-width="420">
    <v-card title="Вход">
      <v-card-text>
        <v-text-field v-model="username" label="Логин" />
        <v-text-field v-model="password" label="Пароль" type="password" />
        <v-alert v-if="error" type="error" :text="error" class="mb-4" />
        <v-btn color="primary" block :disabled="saving" @click="login">Войти</v-btn>
        <v-btn to="/register" variant="text" block>Нет аккаунта? Зарегистрироваться</v-btn>
      </v-card-text>
    </v-card>
  </v-container>
</template>

<script>
import http from '@/api/http'
import { saveToken } from '@/auth'
import { errorText } from '@/api/errors'

export default {
  name: 'LoginView',
  data() {
    return {
      username: '',
      password: '',
      error: '',
      saving: false
    }
  },
  methods: {
    async login() {
      if (this.saving) return
      this.saving = true
      this.error = ''
      try {
        const response = await http.post('/auth/token/login/', {
          username: this.username,
          password: this.password
        })
        saveToken(response.data.auth_token)
        this.$router.push('/rooms')
      } catch (e) {
        this.error = errorText(e)
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
