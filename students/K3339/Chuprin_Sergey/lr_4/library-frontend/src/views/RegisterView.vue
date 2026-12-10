<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import api from '../api'
import { getApiError } from '../utils/apiErrors'

const router = useRouter()

const username = ref('')
const email = ref('')
const password = ref('')
const repeatPassword = ref('')

const error = ref('')
const loading = ref(false)

async function register() {
  error.value = ''

  if (password.value !== repeatPassword.value) {
    error.value = 'Пароли не совпадают'
    return
  }

  loading.value = true

  try {
    await api.post('auth/users/', {
      username: username.value,
      email: email.value,
      password: password.value,
    })

    router.push({
      name: 'login',
      query: { registered: '1' },
    })
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <v-container class="fill-height justify-center">
    <v-card width="450" class="pa-6" elevation="4">
      <v-card-title class="text-center text-h5 mb-4">
        Регистрация
      </v-card-title>

      <v-alert
        v-if="error"
        type="error"
        class="mb-4"
        style="white-space: pre-line"
      >
        {{ error }}
      </v-alert>

      <v-form @submit.prevent="register">
        <v-text-field
          v-model="username"
          label="Имя пользователя"
          prepend-inner-icon="mdi-account"
          variant="outlined"
          required
        />

        <v-text-field
          v-model="email"
          label="Электронная почта"
          type="email"
          prepend-inner-icon="mdi-email"
          variant="outlined"
          required
        />

        <v-text-field
          v-model="password"
          label="Пароль"
          type="password"
          prepend-inner-icon="mdi-lock"
          variant="outlined"
          required
        />

        <v-text-field
          v-model="repeatPassword"
          label="Повторите пароль"
          type="password"
          prepend-inner-icon="mdi-lock-check"
          variant="outlined"
          required
        />

        <v-btn
          type="submit"
          color="primary"
          size="large"
          :loading="loading"
          block
        >
          Зарегистрироваться
        </v-btn>

        <v-btn
          to="/login"
          variant="text"
          class="mt-3"
          block
        >
          Уже есть аккаунт? Войти
        </v-btn>
      </v-form>
    </v-card>
  </v-container>
</template>
