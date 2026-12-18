<template>
  <v-container>
    <v-card max-width="420" class="mx-auto mt-12 pa-5">
      <v-card-title>Авторизация</v-card-title>

      <v-card-text>
        <v-alert
          v-if="$route.query.registered === '1'"
          type="success"
          class="mb-4"
        >
          Учётная запись создана. Войдите в систему.
        </v-alert>

        <v-form @submit.prevent="login">
          <v-text-field
            v-model="username"
            label="Логин"
            autocomplete="username"
            variant="outlined"
          />

          <v-text-field
            v-model="password"
            label="Пароль"
            type="password"
            autocomplete="current-password"
            variant="outlined"
          />

          <v-alert
            v-if="error"
            type="error"
            class="mb-4"
          >
            {{ error }}
          </v-alert>

          <v-btn
            type="submit"
            color="primary"
            block
            :loading="loading"
          >
            Войти
          </v-btn>

          <v-btn
            to="/register"
            variant="text"
            block
            class="mt-2"
          >
            Создать аккаунт
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>
  </v-container>
</template>

<script>
import api, { setToken } from '../services/api'

export default {
  data() {
    return {
      username: '',
      password: '',
      loading: false,
      error: '',
    }
  },

  methods: {
    async login() {
      this.error = ''

      if (!this.username.trim() || !this.password) {
        this.error = 'Введите логин и пароль'
        return
      }

      this.loading = true

      try {
        const response = await api.post('/auth/token/login/', {
          username: this.username.trim(),
          password: this.password,
        })

        setToken(response.data.auth_token)

        this.$router.replace('/')
      } catch (error) {
        if (error.response?.status === 400 ||
            error.response?.status === 401) {
          this.error = 'Неверный логин или пароль'
        } else {
          this.error = 'Не удалось выполнить вход'
        }
      } finally {
        this.loading = false
      }
    },
  },
}
</script>