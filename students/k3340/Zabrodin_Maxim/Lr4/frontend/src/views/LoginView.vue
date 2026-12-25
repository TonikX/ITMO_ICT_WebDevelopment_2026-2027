<template>
  <v-card class="mx-auto mt-10 pa-6" max-width="450">
    <h1 class="mb-4">Агентство «Луч»</h1>
    <h2 class="mb-4">Вход в систему</h2>

    <v-form @submit.prevent="login">
      <v-text-field
        v-model="username"
        label="Логин"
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
        Войти
      </v-btn>
        <v-btn to="/register" variant="text" block>
            Зарегистрироваться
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
      password: '',
      error: ''
    }
  },

  methods: {
    async login() {
      try {
        this.error = ''

        sessionStorage.removeItem('token')

        const response = await api.post('auth/token/login/', {
          username: this.username,
          password: this.password
        })

        sessionStorage.setItem('token', response.data.auth_token)

        this.$router.push('/profile')
      } catch (error) {
        this.error = 'Не удалось войти. Проверьте логин и пароль'
      }
    }
  }
}
</script>