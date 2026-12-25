<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { login } from '../services/auth'

const router = useRouter()
const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function submit() {
  if (!username.value || !password.value) {
    error.value = 'Заполните все поля'
    return
  }

  error.value = ''
  loading.value = true

  try {
    await login(username.value, password.value)
    router.push('/')
  } catch {
    error.value = 'Не удалось войти. Проверьте логин и пароль.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <v-container class="py-12">
    <v-card max-width="420" class="mx-auto pa-6" elevation="3">
      <v-card-title class="text-h5 mb-4">
        Вход в систему
      </v-card-title>

      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>

      <v-form @submit.prevent="submit">
        <v-text-field
          v-model="username"
          label="Логин"
          variant="outlined"
        />

        <v-text-field
          v-model="password"
          label="Пароль"
          type="password"
          variant="outlined"
        />

        <v-btn
          type="submit"
          color="indigo-darken-4"
          :loading="loading"
          block
        >
          Войти
        </v-btn>
      </v-form>
    </v-card>
  </v-container>
</template>
