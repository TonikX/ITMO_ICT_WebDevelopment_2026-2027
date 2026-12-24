<script setup>
import { onMounted, ref } from 'vue'

const props = defineProps(['token'])
const emit = defineEmits(['saved'])

const url = 'http://localhost:5038/api/auth/me'
const email = ref('')
const currentPassword = ref('')
const newPassword = ref('')
const error = ref('')

async function loadProfile() {
  try {
    const response = await fetch(url, {
      headers: { Authorization: `Bearer ${props.token}` } // отправляем токен вошедшего пользователя
    })

    if (!response.ok) {
      error.value = 'Не удалось загрузить профиль'
      return
    }

    const profile = await response.json()
    email.value = profile.email // подставляем текущую почту в форму
  } catch {
    error.value = 'Не удалось подключиться к серверу'
  }
}

async function saveProfile() {
  error.value = ''

  try {
    const response = await fetch(url, {
      method: 'PATCH',
      headers: {
        Authorization: `Bearer ${props.token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        email: email.value,
        currentPassword: currentPassword.value,
        newPassword: newPassword.value
      })
    })

    if (!response.ok) {
      error.value = 'Не удалось сохранить данные'
      return
    }

    emit('saved') // сообщаем app.vue, что профиль обновлён
  } catch {
    error.value = 'Не удалось подключиться к серверу'
  }
}

onMounted(loadProfile) // загружаем данные при открытии профиля
</script>

<template>
  <h2>Профиль</h2>

  <v-form @submit.prevent="saveProfile">
    <v-text-field v-model="email" label="Почта" type="email" />
    <v-text-field v-model="currentPassword" label="Текущий пароль" type="password" />
    <v-text-field v-model="newPassword" label="Новый пароль (необязательно)" type="password" />

    <p v-if="error">{{ error }}</p>

    <v-btn type="submit">Сохранить</v-btn>
  </v-form>
</template>