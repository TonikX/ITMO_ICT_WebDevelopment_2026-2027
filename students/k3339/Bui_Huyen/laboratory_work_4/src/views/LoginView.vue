<template>
  <v-container class="fill-height d-flex align-center justify-center" max-width="480">
    <v-card class="pa-6 w-100" rounded="lg" elevation="3">
      <v-card-title class="text-h5 text-center">Вход в систему зоопарка</v-card-title>
      <v-card-subtitle class="text-center mb-4">Zoo Management System</v-card-subtitle>

      <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4">
        {{ errorMessage }}
      </v-alert>

      <v-form @submit.prevent="submit">
        <v-text-field
          v-model="username"
          label="Имя пользователя"
          prepend-inner-icon="mdi-account"
          autocomplete="username"
          :disabled="auth.loading"
          required
        />
        <v-text-field
          v-model="password"
          label="Пароль"
          prepend-inner-icon="mdi-lock"
          :type="showPassword ? 'text' : 'password'"
          :append-inner-icon="showPassword ? 'mdi-eye-off' : 'mdi-eye'"
          autocomplete="current-password"
          :disabled="auth.loading"
          required
          @click:append-inner="showPassword = !showPassword"
        />
        <v-btn
          type="submit"
          color="primary"
          block
          size="large"
          :loading="auth.loading"
          :disabled="!username.trim() || !password"
        >
          Войти
        </v-btn>
      </v-form>

      <div class="text-center mt-5">
        Нет аккаунта? <RouterLink to="/register">Зарегистрироваться</RouterLink>
      </div>
    </v-card>
  </v-container>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { getApiError } from '@/api/http'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const username = ref('')
const password = ref('')
const showPassword = ref(false)
const errorMessage = ref('')

async function submit(): Promise<void> {
  errorMessage.value = ''
  try {
    await auth.login(username.value.trim(), password.value)
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/'
    await router.replace(redirect)
  } catch (error) {
    errorMessage.value = getApiError(error)
  }
}
</script>
