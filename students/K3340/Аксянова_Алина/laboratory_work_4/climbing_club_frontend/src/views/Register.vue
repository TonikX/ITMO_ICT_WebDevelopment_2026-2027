<template>
  <v-card max-width="450" class="mx-auto mt-10">
    <v-card-title>Регистрация</v-card-title>

    <v-card-text>
      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>

      <v-form @submit.prevent="register">
        <v-text-field
          v-model="username"
          label="Имя пользователя"
          required
        />

        <v-text-field
          v-model="email"
          label="Электронная почта"
          type="email"
          required
        />

        <v-text-field
          v-model="password"
          label="Пароль"
          type="password"
          required
        />

        <v-text-field
          v-model="repeatPassword"
          label="Повторите пароль"
          type="password"
          required
        />

        <v-btn type="submit" color="primary" block>
          Зарегистрироваться
        </v-btn>

        <v-btn to="/login" variant="text" block class="mt-3">
          Уже есть аккаунт? Войти
        </v-btn>
      </v-form>
    </v-card-text>
  </v-card>
</template>

<script>
import api from '../api'

export default {
  name: 'Register',

  data() {
    return {
      username: '',
      email: '',
      password: '',
      repeatPassword: '',
      error: ''
    }
  },

  methods: {
    async register() {
      this.error = ''

      if (!this.username.trim() || !this.email.trim() ||
          !this.password || !this.repeatPassword) {
        this.error = 'Заполните все поля'
        return
      }

      if (this.password !== this.repeatPassword) {
        this.error = 'Пароли не совпадают'
        return
      }

      try {
        await api.post('auth/users/', {
          username: this.username.trim(),
          email: this.email.trim(),
          password: this.password
        })

        this.$router.push('/login?registered=1')
      } catch (error) {
        if (error.response) {
          this.error = Object.values(error.response.data)
            .flat().join(' ')
        } else {
          this.error = 'Сервер недоступен'
        }
      }
    }
  }
}
</script>