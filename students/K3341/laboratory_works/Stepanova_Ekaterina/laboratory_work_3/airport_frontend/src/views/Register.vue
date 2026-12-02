
<template>
  <v-container>
    <v-row justify="center">
      <v-col cols="12" sm="8" md="5">

        <h1 class="text-center mb-5">
          Регистрация
        </h1>

        <v-text-field
          label="Логин"
          v-model="username"
        />

        <v-text-field
          label="Пароль"
          v-model="password"
          type="password"
        />

        <v-text-field
          label="Подтверждение пароля"
          v-model="confirmPassword"
          type="password"
        />

        <v-btn
          color="primary"
          block
          :loading="loading"
          @click="registerUser"
        >
          Зарегистрироваться
        </v-btn>

        <p v-if="message" class="text-success mt-3">
          {{ message }}
        </p>

        <p v-if="errorMessage" class="text-error mt-3">
          {{ errorMessage }}
        </p>

      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()

const username = ref('')
const password = ref('')
const confirmPassword = ref('')

const message = ref('')
const errorMessage = ref('')
const loading = ref(false)

async function registerUser() {
  message.value = ''
  errorMessage.value = ''

  if (!username.value || !password.value || !confirmPassword.value) {
    errorMessage.value = 'Заполните все поля'
    return
  }

  if (password.value !== confirmPassword.value) {
    errorMessage.value = 'Пароли не совпадают'
    return
  }

  loading.value = true

  try {
    await axios.post(
      'http://127.0.0.1:8000/api/v1/auth/users/',
      {
        username: username.value,
        password: password.value
      }
    )

    message.value = 'Регистрация прошла успешно!'

    setTimeout(() => {
      router.push('/login')
    }, 1500)

  } catch (error) {
    const errors = error.response?.data

    errorMessage.value = errors
      ? Object.values(errors).flat().join(' ')
      : 'Ошибка подключения к серверу'

  } finally {
    loading.value = false
  }
}
</script>
