<template>
  <v-container class="d-flex justify-center mt-10">
    <v-card width="450" class="pa-6" elevation="4">

      <div class="text-center mb-5">
        <v-icon size="55" color="primary">mdi-account-plus</v-icon>
        <h2 class="mt-3">Регистрация</h2>
        <p>Создание учётной записи</p>
      </div>

      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>

      <v-form @submit.prevent="register">

        <v-text-field
            v-model="username"
            label="Имя пользователя"
            prepend-inner-icon="mdi-account"
            variant="outlined"
            required
        />

        <v-text-field
            v-model="email"
            label="Электронная почта"
            prepend-inner-icon="mdi-email"
            variant="outlined"
            type="email"
            required
        />

        <v-text-field
            v-model="password"
            label="Пароль"
            prepend-inner-icon="mdi-lock"
            variant="outlined"
            type="password"
            required
        />

        <v-text-field
            v-model="confirmPassword"
            label="Повторите пароль"
            prepend-inner-icon="mdi-lock-check"
            variant="outlined"
            type="password"
            required
        />

        <v-btn
            type="submit"
            color="primary"
            size="large"
            block
            :loading="loading"
        >
          Зарегистрироваться
        </v-btn>

      </v-form>
        <div class="text-center mt-5">
          Уже есть аккаунт?
          <router-link to="/login">
            Войти
          </router-link>
        </div>
    </v-card>
  </v-container>
</template>

<script>
import api from '../api'

export default {
  data() {
    return {
      username: '',
      email: '',
      password: '',
      confirmPassword: '',
      error: '',
      loading: false
    }
  },

  methods: {
    async register() {
      this.error = ''

      if (this.password !== this.confirmPassword) {
        this.error = 'Пароли не совпадают'
        return
      }

      this.loading = true

      try {
        await api.post('/auth/users/', {
          username: this.username,
          email: this.email,
          password: this.password
        })

        alert('Регистрация прошла успешно!')
        this.$router.push('/login')
      } catch (e) {
        const data = e.response?.data

        this.error = data
            ? Object.values(data).flat().join(' ')
            : 'Ошибка соединения с сервером'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>