<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { readFormErrors } from '../api/formErrors.js'
import { useAuthStore } from '../stores/auth.js'
import { useNotificationStore } from '../stores/notification.js'

const auth = useAuthStore()
const notification = useNotificationStore()
const router = useRouter()
const username = ref('')
const password = ref('')
const errors = ref({})
const message = ref('')
const submitting = ref(false)

async function submitLogin() {
  if (submitting.value) {
    return
  }

  errors.value = {}
  message.value = ''
  const login = username.value.trim()

  if (!login) {
    errors.value.username = 'Введите логин.'
  }
  if (!password.value) {
    errors.value.password = 'Введите пароль.'
  }
  if (Object.keys(errors.value).length > 0) {
    return
  }

  submitting.value = true

  try {
    await auth.login(login, password.value)
    password.value = ''
    notification.showSuccess('Вы вошли в систему.')
    await router.replace('/drivers')
  } catch (error) {
    const formError = readFormErrors(error, {
      username: 'Проверьте логин.',
      password: 'Проверьте пароль.',
    }, 'Неверный логин или пароль.')
    errors.value = formError.fields
    message.value = formError.message
    
    if (error.response?.status === 400 && error.response.data?.non_field_errors) {
      message.value = 'Неверный логин или пароль.'
    }
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <h1 class="auth-title mb-5">Вход в систему</h1>
  <v-form novalidate :disabled="submitting" @submit.prevent="submitLogin">
    <v-text-field
      v-model="username"
      name="username"
      label="Логин"
      autocomplete="username"
      required
      :error-messages="errors.username"
    />
    <v-text-field
      v-model="password"
      name="password"
      label="Пароль"
      type="password"
      autocomplete="current-password"
      required
      :error-messages="errors.password"
    />
    <v-alert v-if="message" type="error" variant="tonal" density="comfortable" class="mb-4">
      {{ message }}
    </v-alert>
    <v-btn type="submit" color="primary" block :loading="submitting" :disabled="submitting">
      Войти
    </v-btn>
  </v-form>
  <p class="auth-switch mt-4">
    Нет аккаунта? <router-link to="/register">Зарегистрироваться</router-link>
  </p>
</template>
