```vue
<template>
  <v-container>
    <v-row justify="center">
      <v-col cols="12" sm="6" md="4">

        <h1 class="text-center mb-5">
          Вход админа
        </h1>

        <v-text-field
          label="Логин"
          v-model="login"
        />

        <v-text-field
          label="Пароль"
          v-model="password"
          type="password"
        />

        <p v-if="errorMessage" class="text-error mb-3">
          {{ errorMessage }}
        </p>

        <v-btn
          color="primary"
          block
          :loading="loading"
          @click="loginUser"
        >
          Войти
        </v-btn>
        <div class="text-center mt-4">
        <router-link to="/register">
        Зарегистрироваться
        </router-link>
        </div>

      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()

const login = ref('')
const password = ref('')
const errorMessage = ref('')
const loading = ref(false)

async function loginUser() {
  errorMessage.value = ''

  if (!login.value || !password.value) {
    errorMessage.value = 'Заполните все поля'
    return
  }

  loading.value = true

  try {
    const response = await axios.post(
      'http://127.0.0.1:8000/auth/token/login/',
      {
        username: login.value,
        password: password.value
      }
    )

    localStorage.setItem('token', response.data.auth_token)

    router.push('/dashboard')

  } catch (error) {
    errorMessage.value = 'Неверный логин или пароль'
  } finally {
    loading.value = false
  }
}
</script>
```