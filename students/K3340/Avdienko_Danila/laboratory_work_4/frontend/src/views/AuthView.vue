<script setup>
import { ref } from 'vue'

const emit = defineEmits(['login']) // передаём токен в app.vue после входа

const mode = ref('login') // режим формы определяет адрес запроса
const email = ref('')
const password = ref('')
const message = ref('')

function changeMode(newMode) {
  mode.value = newMode
  message.value = '' // убираем сообщение при смене режима
}

async function submit() {
  message.value = ''
  const action = mode.value // запоминаем, какую операцию выполняем

  try {
    const response = await fetch(`http://localhost:5038/api/auth/${action}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: email.value, password: password.value })
    })

    if (!response.ok) {
      message.value = 'Операция не выполнена'
      return
    }

    if (action === 'register') {
      mode.value = 'login' // после регистрации переключаемся на вход
      password.value = ''
      message.value = 'Аккаунт создан. Теперь войдите.'
      return
    }

    const data = await response.json() // читаем токен из ответа на вход
    emit('login', data.accessToken)
  } catch {
    message.value = 'Не удалось подключиться к серверу'
  }
}
</script>

<template>
  <v-btn @click="changeMode('login')">Вход</v-btn>
  <v-btn @click="changeMode('register')">Регистрация</v-btn>

  <v-form @submit.prevent="submit">
    <v-text-field v-model="email" label="Email" type="email" />
    <v-text-field v-model="password" label="Пароль" type="password" />
    <p v-if="message">{{ message }}</p>
    <v-btn type="submit">
      {{ mode === 'login' ? 'Войти' : 'Зарегистрироваться' }}
    </v-btn>
  </v-form>
</template>