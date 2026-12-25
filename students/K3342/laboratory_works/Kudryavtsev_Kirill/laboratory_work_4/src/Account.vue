<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Wheat } from '@lucide/vue'
import { api, token, user } from './api'

const router = useRouter()
const path = useRoute().path
const register = path === '/register'
const username = ref('')
const password = ref('')
const email = ref(user.value?.email || '')
const newPassword = ref('')
const busy = ref(false)
const error = ref('')
const message = ref('')
const registered = ref(false)

async function submit(action) {
  if (busy.value) return
  busy.value = true
  message.value = ''
  error.value = ''
  try {
    if (action === 'email') {
      user.value = await api('auth/users/me/', 'PATCH', { email: email.value })
      message.value = 'Почта изменена'
    } else if (action === 'password') {
      await api('auth/users/set_password/', 'POST', {
        current_password: password.value, new_password: newPassword.value,
      })
      password.value = ''
      newPassword.value = ''
      message.value = 'Пароль изменён'
    } else {
      const credentials = { username: username.value, password: password.value }
      if (register && !registered.value) {
        await api('auth/users/', 'POST', { ...credentials, email: email.value })
        registered.value = true
      }
      const result = await api('auth/token/login/', 'POST', credentials)
      localStorage.setItem('token', result.auth_token)
      token.value = result.auth_token
      router.replace('/trades')
    }
  } catch (e) {
    error.value = registered.value ? 'Аккаунт создан. Войдите с указанным логином и паролем.' : e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <template v-if="path === '/profile'">
    <h1>Профиль</h1>
    <p v-if="message" class="success" role="status">{{ message }}</p>
    <p v-if="error" role="alert">{{ error }}</p>
    <div class="columns">
      <form class="panel stack" @submit.prevent="submit('email')">
        <h2>{{ user.username }}</h2>
        <label>Электронная почта<input type="email" v-model.trim="email" required></label>
        <v-btn type="submit" :disabled="busy">Сохранить почту</v-btn>
      </form>
      <form class="panel stack" @submit.prevent="submit('password')">
        <h2>Смена пароля</h2>
        <label>Текущий пароль<input type="password" v-model="password" autocomplete="current-password" required></label>
        <label>Новый пароль<input type="password" v-model="newPassword" minlength="8" autocomplete="new-password" required></label>
        <v-btn type="submit" :disabled="busy">Изменить пароль</v-btn>
      </form>
    </div>
  </template>
  <div v-else class="auth">
    <div class="login-box">
      <div class="photo">
        <Wheat :size="40" />
        <div>Товарно-сырьевая<br>биржа</div>
      </div>
      <form class="stack" @submit.prevent="submit('auth')">
        <h1>{{ register ? 'Регистрация' : 'Вход' }}</h1>
        <label>Логин<input v-model.trim="username" required autocomplete="username" maxlength="150"></label>
        <label v-if="register">Электронная почта<input v-model.trim="email" type="email" autocomplete="email" required></label>
        <label>Пароль<input type="password" v-model="password" required
          :minlength="register ? 8 : 1" :autocomplete="register ? 'new-password' : 'current-password'"></label>
        <small v-if="register">Не менее 8 символов</small>
        <p v-if="error" role="alert">{{ error }}</p>
        <v-btn v-if="!registered || busy" type="submit" :loading="busy">{{ register ? 'Зарегистрироваться' : 'Войти' }}</v-btn>
        <RouterLink class="link" :to="register ? '/login' : '/register'">
          {{ register ? 'Вернуться ко входу' : 'Зарегистрироваться' }}
        </RouterLink>
      </form>
    </div>
  </div>
</template>
