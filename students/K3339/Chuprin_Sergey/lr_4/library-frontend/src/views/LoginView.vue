<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function login() {
  error.value = ''
  loading.value = true

  try {
    await auth.login(username.value, password.value)
    router.push('/')
  } catch (e) {
    error.value = e.response
      ? 'Не удалось войти. Проверьте данные.'
      : 'Нет соединения с сервером.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <v-container class="fill-height justify-center">
    <v-card width="420" class="pa-6" elevation="4">
      <v-card-title class="text-center text-h5 mb-4">
        Вход в библиотеку
      </v-card-title>

      <v-alert
        v-if="route.query.registered === '1'"
        type="success"
        class="mb-4"
      >
        Регистрация прошла успешно. Теперь войдите в аккаунт.
      </v-alert>

      <v-alert
        v-if="route.query.passwordChanged === '1'"
        type="success"
        class="mb-4"
      >
        Пароль изменён. Войдите с новым паролем.
      </v-alert>

      <v-alert
        v-if="error"
        type="error"
        class="mb-4"
      >
        {{ error }}
      </v-alert>

      <v-form @submit.prevent="login">
        <v-text-field
          v-model="username"
          label="Имя пользователя"
          prepend-inner-icon="mdi-account"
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

        <v-btn
          type="submit"
          color="primary"
          size="large"
          :loading="loading"
          block
        >
          Войти
        </v-btn>

        <v-btn
          to="/register"
          variant="text"
          class="mt-3"
          block
        >
          Нет аккаунта? Зарегистрироваться
        </v-btn>
      </v-form>
    </v-card>
  </v-container>
</template>
