<script setup>
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { mdiArrowRight, mdiEyeOutline, mdiEyeOffOutline } from '@mdi/js'
import { api, currentUser, message, clearUser, errorText } from '../api.js'

const route = useRoute()
const router = useRouter()
const signup = computed(() => route.path === '/register')
const username = ref('')
const password = ref('')
const email = ref('')
const visible = ref(false)
const busy = ref(false)
const error = ref('')

async function submit() {
  error.value = ''
  busy.value = true
  const credentials = { username: username.value.trim(), password: password.value }
  try {
    clearUser()
    if (signup.value) {
      await api.post('auth/users/', { ...credentials, email: email.value.trim() })
      message.value = 'Аккаунт создан. Войдите со своим логином и паролем.'
      await router.push('/login')
    } else {
      const { data } = await api.post('auth/token/login/', credentials)
      sessionStorage.setItem('clubToken', data.auth_token)
      await currentUser()
      await router.replace('/ascents')
    }
  } catch (e) {
    clearUser()
    error.value = errorText(e)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="scene">
    <div class="brand"><img src="/mark.svg" alt="">Клуб «Восход»</div>
    <div>
      <h1>Журнал<br>восхождений</h1>
    </div>
  </section>
  <form class="login stack" @submit.prevent="submit">
    <h2>{{ signup ? 'Регистрация' : 'Вход в клуб' }}</h2>
    <v-text-field v-model="username" label="Логин" autocomplete="username" name="username" spellcheck="false" maxlength="150" required />
    <v-text-field v-if="signup" v-model="email" label="Электронная почта" type="email" autocomplete="email" name="email" spellcheck="false" required />
    <v-text-field v-model="password" :type="visible ? 'text' : 'password'" label="Пароль" name="password"
      :autocomplete="signup ? 'new-password' : 'current-password'" required
      :append-inner-icon="visible ? mdiEyeOffOutline : mdiEyeOutline"
      @click:append-inner="visible = !visible"/>
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <v-btn type="submit" color="primary" :loading="busy" height="50" :append-icon="mdiArrowRight">
      {{ signup ? 'Зарегистрироваться' : 'Войти' }}
    </v-btn>
    <p v-if="signup">Уже есть аккаунт? <RouterLink to="/login">Войти</RouterLink></p>
    <p v-else>Впервые в клубе? <RouterLink to="/register">Зарегистрироваться</RouterLink></p>
  </form>
</template>
