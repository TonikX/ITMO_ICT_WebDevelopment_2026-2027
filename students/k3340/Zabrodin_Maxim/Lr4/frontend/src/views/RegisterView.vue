<template>
  <v-card class="mx-auto mt-10 pa-6" max-width="450">
    <h1 class="mb-4">Регистрация</h1>

    <v-form @submit.prevent="register">
      <v-text-field
        v-model="username"
        label="Логин"
      />

      <v-text-field
        v-model="email"
        label="Email"
        type="email"
      />

      <v-text-field
        v-model="password"
        label="Пароль"
        type="password"
      />

      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>

      <v-btn color="primary" type="submit" block>
        Зарегистрироваться
      </v-btn>

      <v-btn to="/login" variant="text" block>
        Уже есть аккаунт? Войти
      </v-btn>
    </v-form>
  </v-card>
</template>

<script>
import api from '@/api'

export default {
  data() {
    return {
      username: '',
      email: '',
      password: '',
      error: ''
    }
  },

  methods: {
    async register() {
      try {
        this.error = ''

        await api.post('auth/users/', {
          username: this.username,
          email: this.email,
          password: this.password
        })

        this.$router.push('/login')
      } catch (error) {
        this.error = JSON.stringify(error.response?.data)
          || 'Ошибка регистрации'
      }
    }
  }
}
</script>