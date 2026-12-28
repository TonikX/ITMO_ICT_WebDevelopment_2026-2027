<script setup>
import { ref } from 'vue'
import { api, run, user, busy, error, clearSession } from './api'

const register = ref(false)
const username = ref('')
const password = ref('')
const next = ref('')
const email = ref(user.value?.email || '')
const message = ref('')

function login() {
  run(async () => {
    const credentials = { username: username.value, password: password.value }
    if (register.value) {
      await api('api/auth/users/', 'POST', { ...credentials, email: email.value })
      register.value = false
    }
    const result = await api('api/auth/token/login/', 'POST', credentials)
    sessionStorage.token = result.auth_token
    password.value = ''
    user.value = await api('api/auth/users/me/')
  })
}
function update() {
  message.value = ''
  run(async () => {
    user.value = await api('api/auth/users/me/', 'PATCH', { email: email.value })
    message.value = 'Адрес сохранён'
  })
}
function changePassword() {
  message.value = ''
  run(async () => {
    await api('api/auth/users/set_password/', 'POST', {
      current_password: password.value, new_password: next.value
    })
    clearSession()
    alert('Пароль изменён. Войдите снова.')
  })
}
</script>

<template>
  <v-card class="account">
    <p v-if="message">{{ message }}</p>
    <form v-if="!user" @submit.prevent="login">
      <h1>{{ register ? 'Регистрация' : 'Вход в клуб' }}</h1>
      <label>Логин<input v-model.trim="username" required autocomplete="username"></label>
      <label v-if="register">Почта (необязательно)<input v-model.trim="email" type="email"></label>
      <label>Пароль<input v-model="password" type="password" required></label>
      <v-btn type="submit" :disabled="busy">{{ register ? 'Создать аккаунт' : 'Войти' }}</v-btn>
      <v-btn variant="text" @click="register=!register; error=''">{{ register ? 'Ко входу' : 'Регистрация' }}</v-btn>
    </form>
    <template v-else>
      <h1>Профиль</h1>
      <p>{{ user.username }} · {{ user.is_staff ? 'Сотрудник' : 'Пользователь' }}</p>
      <form @submit.prevent="update">
        <label>Электронная почта<input type="email" v-model.trim="email"></label>
        <v-btn type="submit" :disabled="busy">Сохранить</v-btn>
      </form>
      <form @submit.prevent="changePassword">
        <label>Текущий пароль<input type="password" required v-model="password"></label>
        <label>Новый пароль<input type="password" required minlength="8" v-model="next"></label>
        <v-btn type="submit" :disabled="busy">Сменить пароль</v-btn>
      </form>
    </template>
  </v-card>
</template>
