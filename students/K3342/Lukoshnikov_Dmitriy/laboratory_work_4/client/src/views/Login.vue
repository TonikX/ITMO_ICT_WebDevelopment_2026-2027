<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, user, restore, errorText, notice } from '../api'

const router = useRouter()
const register = useRoute().path === '/register'
const username = ref('')
const email = ref('')
const password = ref('')
const again = ref('')
const visible = ref(false)
const error = ref('')
const saving = ref(false)

async function submit() {
  error.value = ''
  if (register && password.value !== again.value) {
    error.value = 'Пароли не совпадают'
    return
  }
  saving.value = true
  try {
    const data = { username: username.value, password: password.value }
    if (register) await api.post('auth/users/', { ...data, email:email.value })
    const response = await api.post('auth/token/login/',data)
    sessionStorage.setItem('token',response.data.auth_token)
    await restore()
    if (user.value) router.replace(user.value.is_staff ? '/' : '/profile')
    else error.value = notice.value
  } catch(e) { error.value = errorText(e) }
  finally { saving.value = false }
}
</script>
<template>
  <div class="login">
    <form class="panel stack" @submit.prevent="submit">
      <h1>{{ register ? 'Создать аккаунт' : 'Вход в систему' }}</h1>
      <label>Логин<input v-model.trim="username" autocomplete="username" required></label>
      <label v-if="register">Электронная почта<input type="email" v-model.trim="email" autocomplete="email" required></label>
      <label>Пароль<input :type="visible ? 'text' : 'password'" v-model="password" :autocomplete="register ? 'new-password' : 'current-password'" required></label>
      <label v-if="register">Повторите пароль<input v-model="again" :type="visible ? 'text' : 'password'" autocomplete="new-password" required></label>
      <label class="check"><input v-model="visible" type="checkbox">Показать пароль</label>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <v-btn class="primary" type="submit" :loading="saving">{{ register ? 'Зарегистрироваться' : 'Войти' }}</v-btn>
      <router-link :to="register ? '/login' : '/register'">{{ register ? 'Войти' : 'Зарегистрироваться' }}</router-link>
    </form>
    <router-link to="/hi">Практика 4.2</router-link>
  </div>
</template>
