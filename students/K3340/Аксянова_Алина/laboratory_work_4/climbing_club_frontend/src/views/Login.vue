<template>
  <v-card max-width="450" class="mx-auto mt-10">
    <v-card-title>Вход в систему</v-card-title>

    <v-card-text>
      <v-alert
        v-if="$route.query.registered"
        type="success"
        class="mb-4"
      >
        Регистрация прошла успешно
      </v-alert>

      <v-alert
        v-if="$route.query.changed"
        type="success"
        class="mb-4"
      >
        Пароль успешно изменён. Войдите повторно.
      </v-alert>

      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>


      <v-form @submit.prevent="login">
        <v-text-field
          v-model="username"
          label="Имя пользователя"
          required
        />

        <v-text-field
          v-model="password"
          label="Пароль"
          type="password"
          required
        />

        <v-btn type="submit" color="primary" block>
          Войти
        </v-btn>

        <v-btn to="/register" variant="text" block class="mt-3">
          Регистрация
        </v-btn>
      </v-form>
    </v-card-text>
  </v-card>
</template>

<script>
import api, { setToken } from '../api'

export default {
  name: 'Login',

  data() {
    return {
      username: '',
      password: '',
      error: ''
    }
  },

  methods: {
    async login() {
      this.error = ''

      if (!this.username.trim() || !this.password) {
        this.error = 'Заполните все поля'
        return
      }

      try {
        const response = await api.post('auth/token/login/', {
          username: this.username.trim(),
          password: this.password
        })

        setToken(response.data.auth_token)

        this.$router.push('/')
      } catch (error) {
        this.error = error.response
          ? 'Неверное имя пользователя или пароль'
          : 'Сервер недоступен'
      }
    }
  }
}
</script>