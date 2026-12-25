<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../services/api'

const router = useRouter()
const username = ref('')
const email = ref('')
const password = ref('')
const confirmPassword = ref('')
const error = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''

  if (!username.value || !email.value || !password.value) {
    error.value = 'Заполните все поля'
    return
  }

  if (password.value !== confirmPassword.value) {
    error.value = 'Пароли не совпадают'
    return
  }

  loading.value = true

  try {
    await api.post('/auth/users/', {
      username: username.value,
      email: email.value,
      password: password.value,
    })
    router.push('/login')
  } catch (e) {
    error.value = e.response?.data
      ? Object.values(e.response.data).flat().join(' ')
      : 'Ошибка соединения с сервером'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <v-container class="py-12">
    <v-card max-width="460" class="mx-auto pa-6" elevation="3">
      <v-card-title class="text-h5 mb-4">
        Регистрация
      </v-card-title>

      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>

      <v-form @submit.prevent="submit">
        <v-text-field
          v-model="username"
          label="Логин"
          variant="outlined"
        />

        <v-text-field
          v-model="email"
          label="Email"
          type="email"
          variant="outlined"
        />

        <v-text-field
          v-model="password"
          label="Пароль"
          type="password"
          variant="outlined"
        />

        <v-text-field
          v-model="confirmPassword"
          label="Повторите пароль"
          type="password"
          variant="outlined"
        />

        <v-btn
          type="submit"
          color="indigo-darken-4"
          :loading="loading"
          block
        >
          Зарегистрироваться
        </v-btn>

        <v-btn to="/login" variant="text" block class="mt-2">
          Уже есть аккаунт
        </v-btn>
      </v-form>
    </v-card>
  </v-container>
</template>
