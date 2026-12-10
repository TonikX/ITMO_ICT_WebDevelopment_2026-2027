<script>
import { api, signIn, errorMessage } from '../session.js'
export default {
  props: { register: Boolean },
  data() { return { username: '', password: '', repeat: '', busy: false, message: '' } },
  methods: {
    async submit() {
      this.message = ''
      this.busy = true
      const credentials = { username: this.username.trim(), password: this.password }
      try {
        if (this.register) {
          await api.post('auth/users/', { ...credentials, re_password: this.repeat })
          await this.$router.push({ path: '/login', query: { registered: '1' } })
        } else {
          await signIn(credentials)
          await this.$router.push('/')
        }
      } catch (error) { this.message = errorMessage(error) }
      finally { this.busy = false }
    },
  },
}
</script>
<template>
  <h1>{{ register ? 'Регистрация' : 'Вход в кабинет' }}</h1>
  <p v-if="!register && $route.query.registered" role="status">Аккаунт создан. Введите логин и пароль.</p>
  <form @submit.prevent="submit">
    <label>Логин<input v-model="username" autocomplete="username" required maxlength="150"></label>
    <label>Пароль<input v-model="password" type="password" :autocomplete="register ? 'new-password' : 'current-password'" required></label>
    <label v-if="register">Повторите пароль<input v-model="repeat" type="password" autocomplete="new-password" required></label>
    <p v-if="message" role="alert">{{ message }}</p>
    <v-btn class="action" type="submit" :disabled="busy">{{ register ? 'Создать аккаунт' : 'Войти' }}</v-btn>
    <router-link :to="register ? '/login' : '/register'">{{ register ? 'Уже есть аккаунт' : 'Зарегистрироваться' }}</router-link>
  </form>
</template>
