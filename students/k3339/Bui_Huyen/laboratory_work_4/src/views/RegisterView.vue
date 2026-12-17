<template>
  <v-container class="fill-height d-flex align-center justify-center" max-width="480">
    <v-card class="pa-6 w-100" rounded="lg" elevation="3">
      <v-card-title class="text-h5 text-center">Регистрация</v-card-title>
      <v-card-subtitle class="text-center mb-4">Создание учётной записи</v-card-subtitle>

      <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4">
        {{ errorMessage }}
      </v-alert>
      <v-alert v-if="successMessage" type="success" variant="tonal" class="mb-4">
        {{ successMessage }}
      </v-alert>

      <v-form @submit.prevent="submit">
        <v-text-field
          v-model="username"
          label="Имя пользователя"
          autocomplete="username"
          :disabled="auth.loading"
          required
        />
        <v-text-field
          v-model="email"
          label="Электронная почта"
          type="email"
          autocomplete="email"
          :disabled="auth.loading"
          required
        />
        <v-text-field
          v-model="password"
          label="Пароль"
          type="password"
          autocomplete="new-password"
          :disabled="auth.loading"
          required
        />
        <v-text-field
          v-model="passwordConfirm"
          label="Повторите пароль"
          type="password"
          autocomplete="new-password"
          :disabled="auth.loading"
          required
        />
        <v-btn
          type="submit"
          color="primary"
          block
          size="large"
          :loading="auth.loading"
          :disabled="!canSubmit"
        >
          Зарегистрироваться
        </v-btn>
      </v-form>

      <div class="text-center mt-5">
        Уже есть аккаунт? <RouterLink to="/login">Войти</RouterLink>
      </div>
    </v-card>
  </v-container>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { getApiError } from '@/api/http'

const auth = useAuthStore()
const username = ref('')
const email = ref('')
const password = ref('')
const passwordConfirm = ref('')
const errorMessage = ref('')
const successMessage = ref('')

const canSubmit = computed(() =>
  Boolean(
    username.value.trim() &&
    email.value.trim() &&
    password.value &&
    password.value === passwordConfirm.value,
  ),
)

async function submit(): Promise<void> {
  errorMessage.value = ''
  successMessage.value = ''

  if (password.value !== passwordConfirm.value) {
    errorMessage.value = 'Пароли не совпадают.'
    return
  }

  try {
    await auth.register({
      username: username.value.trim(),
      email: email.value.trim(),
      password: password.value,
    })
    successMessage.value = 'Регистрация завершена. Теперь перейдите на страницу входа.'
  } catch (error) {
    errorMessage.value = getApiError(error)
  }
}
</script>
