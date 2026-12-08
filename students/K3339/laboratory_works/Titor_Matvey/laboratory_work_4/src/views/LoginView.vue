<template>
  <v-row justify="center">
    <v-col cols="12" md="5">
      <v-card>
        <v-card-title>Вход в систему</v-card-title>
        <v-card-text>
          <v-text-field v-model="username" label="Логин" />
          <v-text-field v-model="password" label="Пароль" type="password" />
          <v-alert v-if="error" type="error" density="compact">{{ error }}</v-alert>
          <v-btn color="indigo-darken-3" block class="mt-2" @click="login">Войти</v-btn>
          <p class="text-body-2 mt-3">
            Нет аккаунта? <router-link to="/register">Зарегистрируйтесь</router-link>
          </p>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<script>
import api from '../api'

export default {
  data() {
    return { username: '', password: '', error: '' }
  },
  methods: {
    async login() {
      this.error = ''
      try {
        const r = await api.post('token/login/', {
          username: this.username,
          password: this.password,
        })
        localStorage.setItem('token', r.data.auth_token)
        localStorage.setItem('username', this.username)
        this.$router.push({ name: 'home' })
      } catch {
        this.error = 'Неверный логин или пароль'
      }
    },
  },
}
</script>
