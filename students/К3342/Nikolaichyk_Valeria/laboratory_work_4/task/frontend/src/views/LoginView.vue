<template>
  <v-container class="d-flex justify-center mt-10">
    <v-card width="450" class="pa-6" elevation="4">

      <div class="text-center mb-5">
        <v-icon size="55" color="primary">mdi-account-circle</v-icon>
        <h2 class="mt-3">Вход в систему</h2>
        <p>Информационная система зоопарка</p>
      </div>

      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>

      <v-form @submit.prevent="login">

        <v-text-field
            v-model="username"
            label="Имя пользователя"
            prepend-inner-icon="mdi-account"
            variant="outlined"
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

        <v-btn
            type="submit"
            color="primary"
            size="large"
            block
            :loading="loading"
        >
          Войти
        </v-btn>

      </v-form>

      <div class="text-center mt-5">
        Нет аккаунта?
        <router-link to="/register">
          Зарегистрироваться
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
      password: '',
      error: '',
      loading: false
    }
  },

  methods: {
    async login() {
      this.error = ''
      this.loading = true

      try {
        const response = await api.post('/auth/token/login/', {
          username: this.username,
          password: this.password
        })

        localStorage.setItem('token', response.data.auth_token)

        this.$router.push('/home')

      } catch (e) {
        this.error = e.response
            ? 'Не удалось войти. Проверьте учётные данные.'
            : 'Ошибка соединения с сервером'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>