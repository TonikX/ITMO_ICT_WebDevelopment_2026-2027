<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { useNotificationStore } from '../stores/notification.js'

const router = useRouter()
const notification = useNotificationStore()
const username = ref('')
const email = ref('')
const password = ref('')
const errors = ref({})
const message = ref('')
const submitting = ref(false)

async function submitRegistration() {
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

  const data = { username: login, password: password.value }
  const address = email.value.trim()
  if (address) {
    data.email = address
  }

  submitting.value = true

  try {
    await apiClient.post('/auth/users/', data)
    password.value = ''
    notification.showSuccess('Учётная запись создана.')
    await router.replace('/login')
  } catch (error) {
    const formError = readFormErrors(error, {
      username: 'Проверьте логин. Если он занят, укажите другой.',
      email: 'Введите корректный адрес электронной почты.',
      password: 'Пароль не соответствует требованиям. Используйте более сложный пароль.',
    })
    errors.value = formError.fields
    message.value = formError.message
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <h1 class="auth-title mb-5">Регистрация</h1>
  <v-form novalidate :disabled="submitting" @submit.prevent="submitRegistration">
    <v-text-field
      v-model="username"
      name="username"
      label="Логин"
      autocomplete="username"
      required
      :error-messages="errors.username"
    />
    <v-text-field
      v-model="email"
      name="email"
      label="Электронная почта (необязательно)"
      type="email"
      autocomplete="email"
      :error-messages="errors.email"
    />
    <v-text-field
      v-model="password"
      name="password"
      label="Пароль"
      type="password"
      autocomplete="new-password"
      required
      :error-messages="errors.password"
    />
    <v-alert v-if="message" type="error" variant="tonal" density="comfortable" class="mb-4">
      {{ message }}
    </v-alert>
    <v-btn type="submit" color="primary" block :loading="submitting" :disabled="submitting">
      Зарегистрироваться
    </v-btn>
  </v-form>
  <p class="auth-switch mt-4">
    Уже есть аккаунт? <router-link to="/login">Войти</router-link>
  </p>
</template>
