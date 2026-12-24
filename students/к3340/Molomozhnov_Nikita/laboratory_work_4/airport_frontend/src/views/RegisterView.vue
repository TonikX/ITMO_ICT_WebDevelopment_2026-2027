<template>
  <v-container class="fill-height" fluid>
    <v-row align="center" justify="center">
      <v-col cols="12" sm="8" md="4">
        <v-card>
          <v-card-title>Регистрация</v-card-title>
          <v-card-text>
            <v-text-field label="Логин" v-model="username" />
            <v-text-field label="Email" v-model="email" />
            <v-text-field label="Пароль" type="password" v-model="password" />
            <v-alert v-if="error" type="error" class="mb-2">{{ error }}</v-alert>
            <v-btn color="primary" block :loading="loading" @click="register">Зарегистрироваться</v-btn>
            <v-btn variant="text" block to="/login">Назад ко входу</v-btn>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()

const username = ref('')
const email = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

async function register() {
  error.value = ''
  loading.value = true
  try {
    await auth.register({ username: username.value, email: email.value, password: password.value })
    await auth.login(username.value, password.value)
    router.push('/home')
  } catch (e) {
    console.error('REGISTER ERROR:', e.response?.data)
    error.value = e.response?.data ? JSON.stringify(e.response.data) : 'Ошибка регистрации'
  } finally {
    loading.value = false
  }
}
</script>