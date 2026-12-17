<template>
  <v-container max-width="420">
    <v-card title="Регистрация">
      <v-card-text>
        <v-text-field v-model="username" label="Логин" />
        <v-text-field v-model="email" label="Email" />
        <v-text-field v-model="password" label="Пароль" type="password" />
        <v-alert v-if="error" type="error" :text="error" class="mb-4" />
        <v-btn color="primary" block :disabled="saving" @click="register">Создать аккаунт</v-btn>
        <v-btn to="/login" variant="text" block>Уже есть аккаунт? Войти</v-btn>
      </v-card-text>
    </v-card>
  </v-container>
</template>

<script>
import http from '@/api/http'
import { errorText } from '@/api/errors'

export default {
  name: 'RegisterView',
  data() {
    return {
      username: '',
      email: '',
      password: '',
      error: '',
      saving: false
    }
  },
  methods: {
    async register() {
      if (this.saving) return
      this.saving = true
      this.error = ''
      try {
        await http.post('/auth/users/', {
          username: this.username,
          email: this.email,
          password: this.password
        })
        this.$router.push({ name: 'login' })
      } catch (e) {
        this.error = errorText(e)
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
