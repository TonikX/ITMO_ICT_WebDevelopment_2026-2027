<template>
  <v-container>
    <v-card max-width="420" class="mx-auto mt-12 pa-5">
      <v-card-title>Регистрация</v-card-title>

      <v-card-text>
        <v-form @submit.prevent="register">
          <v-text-field
            v-model="username"
            label="Логин"
            autocomplete="username"
            variant="outlined"
          />

          <v-text-field
            v-model="email"
            label="Электронная почта"
            type="email"
            autocomplete="email"
            variant="outlined"
          />

          <v-text-field
            v-model="password"
            label="Пароль"
            type="password"
            autocomplete="new-password"
            variant="outlined"
          />

          <v-text-field
            v-model="confirmPassword"
            label="Повторите пароль"
            type="password"
            autocomplete="new-password"
            variant="outlined"
          />

          <v-alert v-if="error" type="error" class="mb-4">
            {{ error }}
          </v-alert>

          <v-btn
            type="submit"
            color="primary"
            block
            :loading="loading"
          >
            Зарегистрироваться
          </v-btn>

          <v-btn
            to="/login"
            variant="text"
            block
            class="mt-2"
          >
            Уже есть аккаунт? Войти
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>
  </v-container>
</template>

<script>
import api from '../services/api'

export default {
  data() {
    return {
      username: '',
      email: '',
      password: '',
      confirmPassword: '',
      loading: false,
      error: '',
    }
  },

  methods: {
    async register() {
      this.error = ''

      if (!this.username.trim() || !this.email.trim() || !this.password) {
        this.error = 'Заполните все поля'
        return
      }

      if (this.password !== this.confirmPassword) {
        this.error = 'Пароли не совпадают'
        return
      }

      this.loading = true

      try {
        await api.post('/auth/users/', {
          username: this.username.trim(),
          email: this.email.trim(),
          password: this.password,
        })

        this.$router.push({
          path: '/login',
          query: { registered: '1' },
        })
      } catch (error) {
        const data = error.response?.data

        this.error = data && typeof data === 'object'
          ? Object.values(data).flat().join(' ')
          : 'Не удалось создать учётную запись'
      } finally {
        this.loading = false
      }
    },
  },
}
</script>