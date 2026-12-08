<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errorText, request } from '../api'
import { loginNotice, setToken } from '../session'

const route = useRoute()
const router = useRouter()
const registration = computed(() => route.name === 'register')
const username = ref('')
const password = ref('')
const repeatPassword = ref('')
const status = ref(loginNotice.value)
loginNotice.value = ''
const errorMessage = ref('')
const busy = ref(false)

async function submit() {
  if (busy.value) return
  errorMessage.value = ''
  status.value = ''
  if (registration.value && password.value !== repeatPassword.value) {
    errorMessage.value = 'Пароли должны совпадать.'
    return
  }

  busy.value = true
  const body = { username: username.value, password: password.value }
  try {
    if (registration.value) {
      await request('/auth/users/', {
        method: 'POST', body: { ...body, re_password: repeatPassword.value }, publicRequest: true,
      })
      loginNotice.value = 'Учётная запись создана. Войдите с новым логином и паролем.'
      await router.push({ name: 'login', query: { next: route.query.next } })
    } else {
      const session = await request('/auth/token/login/', { method: 'POST', body, publicRequest: true })
      const next = route.query.next
      setToken(session.auth_token)
      await router.replace(typeof next === 'string' && next.startsWith('/') && !next.startsWith('//')
        && router.resolve(next).meta.restricted ? next : '/')
    }
  } catch (error) {
    errorMessage.value = errorText(error)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <v-card class="surface auth-card" rounded="xl" elevation="0">
    <v-card-text class="pa-6 pa-sm-8">
      <h1>{{ registration ? 'Регистрация' : 'Вход' }}</h1>
      <v-alert v-if="status" type="success" class="mt-4" role="status">{{ status }}</v-alert>
      <form @submit.prevent="submit">
        <v-text-field v-model.trim="username" label="Логин" autocomplete="username" maxlength="150" required />
        <v-text-field v-model="password" label="Пароль" type="password"
          :autocomplete="registration ? 'new-password' : 'current-password'" required />
        <v-text-field v-if="registration" v-model="repeatPassword" label="Повторите пароль"
          type="password" autocomplete="new-password" required />
        <v-alert v-if="errorMessage" type="error" class="form-error mb-4" role="alert">{{ errorMessage }}</v-alert>
        <v-btn type="submit" color="primary" :loading="busy" block>
          {{ registration ? 'Создать учётную запись' : 'Войти' }}
        </v-btn>
      </form>
      <v-btn class="mt-3" variant="text" block
        :to="{ name: registration ? 'login' : 'register', query: { next: route.query.next } }">
        {{ registration ? 'У меня есть учётная запись' : 'Зарегистрироваться' }}
      </v-btn>
    </v-card-text>
  </v-card>
</template>
