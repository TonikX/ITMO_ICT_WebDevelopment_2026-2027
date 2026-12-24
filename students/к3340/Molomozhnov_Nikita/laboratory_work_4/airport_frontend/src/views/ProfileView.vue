<template>
  <div>
    <h1 class="mb-4">Личный кабинет</h1>

    <v-card class="mb-4" max-width="600">
      <v-card-title>Мои данные</v-card-title>
      <v-card-text>
        <div v-if="auth.user">
          <p><strong>ID:</strong> {{ auth.user.id }}</p>
          <p><strong>Логин:</strong> {{ auth.user.username }}</p>
          <p><strong>Email:</strong> {{ auth.user.email }}</p>
        </div>
        <div v-else>Загрузка...</div>
      </v-card-text>
    </v-card>

    <v-card max-width="600">
      <v-card-title>Смена пароля</v-card-title>
      <v-card-text>
        <v-text-field label="Текущий пароль" type="password" v-model="current_password" />
        <v-text-field label="Новый пароль" type="password" v-model="new_password" />
        <v-alert v-if="message" :type="success ? 'success' : 'error'" class="mb-2">{{ message }}</v-alert>
        <v-btn color="primary" :loading="loading" @click="changePassword">Сменить пароль</v-btn>
      </v-card-text>
    </v-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import http from '@/api/http'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const current_password = ref('')
const new_password = ref('')
const loading = ref(false)
const message = ref('')
const success = ref(false)

onMounted(async () => {
  if (!auth.user) await auth.fetchMe()
})

async function changePassword() {
  message.value = ''
  loading.value = true
  try {
    await http.post('/auth/users/set_password/', {
      current_password: current_password.value,
      new_password: new_password.value,
    })
    success.value = true
    message.value = 'Пароль изменён'
    current_password.value = ''
    new_password.value = ''
  } catch (e) {
    success.value = false
    message.value = e.response?.data ? JSON.stringify(e.response.data) : 'Ошибка смены пароля'
  } finally {
    loading.value = false
  }
}
</script>