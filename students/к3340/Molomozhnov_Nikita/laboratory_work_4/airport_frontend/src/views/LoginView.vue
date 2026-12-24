<template>
  <v-container class="fill-height" fluid>
    <v-row align="center" justify="center">
      <v-col cols="12" sm="8" md="4">
        <v-card>
          <v-card-title>Вход в систему</v-card-title>
          <v-card-text>
            <v-text-field label="Логин" v-model="username" />
            <v-text-field label="Пароль" type="password" v-model="password" />
            <v-alert v-if="error" type="error" class="mb-2">{{ error }}</v-alert>
            <v-btn color="primary" block :loading="loading" @click="login">Войти</v-btn>
            <v-btn variant="text" block to="/register">Регистрация</v-btn>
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
const password = ref('')
const loading = ref(false)
const error = ref('')

async function login() {
  error.value = ''
  loading.value = true
  try {
    await auth.login(username.value, password.value)
    router.push('/home')
  } catch (e) {
    error.value = e.response?.data?.non_field_errors?.[0] || 'Ошибка входа'
  } finally {
    loading.value = false
  }
}
</script>