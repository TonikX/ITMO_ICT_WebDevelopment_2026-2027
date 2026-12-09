<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { messageForError, save } from '../api.js'
import { clearSession, loadProfile, session } from '../session.js'

const router = useRouter()
const error = ref('')
const message = ref('')
const email = ref('')
const username = ref('')
const usernamePassword = ref('')
const currentPassword = ref('')
const newPassword = ref('')
const confirmation = ref('')
const busy = ref(true)

async function refresh() {
  await loadProfile()
  email.value = session.profile.email || ''
  username.value = session.profile.username
}

async function apply(action) {
  busy.value = true
  error.value = ''
  message.value = ''
  try {
    if (action === 'email') await save('patch', 'auth/users/me/', { email: email.value.trim() })
    if (action === 'username') {
      await save('post', 'auth/users/set_username/', { current_password: usernamePassword.value, new_username: username.value.trim() })
      usernamePassword.value = ''
    }
    if (action === 'password') {
      if (newPassword.value !== confirmation.value) throw new Error('Пароли должны совпадать.')
      await save('post', 'auth/users/set_password/', { current_password: currentPassword.value, new_password: newPassword.value })
      clearSession()
      session.notice = 'Пароль изменён. Войдите с новым паролем.'
      await router.replace('/login')
      return
    }
    message.value = 'Учётные данные сохранены.'
    await refresh()
  } catch (problem) {
    error.value = messageForError(problem, { email: 'Почта', new_username: 'Логин', current_password: 'Текущий пароль', new_password: 'Новый пароль' })
  } finally {
    busy.value = false
  }
}

onMounted(async () => {
  try { await refresh() } catch (problem) { error.value = messageForError(problem) }
  finally { busy.value = false }
})
</script>

<template>
  <h1>Личный кабинет</h1>
  <p class="subtitle">Учётные данные сотрудника</p>
  <v-progress-linear v-if="busy" indeterminate color="primary" />
  <v-alert v-if="error" type="error" variant="tonal" class="error">{{ error }}</v-alert>
  <v-alert v-if="message" type="success" variant="tonal" role="status" class="mb-4">{{ message }}</v-alert>
  <div v-if="session.profile" class="cols">
    <v-card class="panel">
      <h2>Почта</h2>
      <form @submit.prevent="apply('email')">
        <label class="field">Электронная почта<input v-model="email" type="email" maxlength="254" autocomplete="email" required></label>
        <v-btn class="mt-4" type="submit" :disabled="busy" color="primary">Сохранить почту</v-btn>
      </form>
    </v-card>
    <v-card class="panel">
      <h2>Имя пользователя</h2>
      <form @submit.prevent="apply('username')">
        <label class="field">Новый логин<input v-model="username" autocomplete="username" maxlength="150" required></label>
        <label class="field mt-3">Текущий пароль<input v-model="usernamePassword" type="password" autocomplete="current-password" required></label>
        <v-btn class="mt-4" type="submit" :disabled="busy" color="primary">Сменить логин</v-btn>
      </form>
    </v-card>
    <v-card class="panel">
      <h2>Пароль</h2>
      <form @submit.prevent="apply('password')">
        <label class="field">Текущий пароль<input v-model="currentPassword" type="password" autocomplete="current-password" required></label>
        <label class="field mt-3">Новый пароль<input v-model="newPassword" type="password" autocomplete="new-password" minlength="8" required></label>
        <label class="field mt-3">Повторите пароль<input v-model="confirmation" type="password" autocomplete="new-password" minlength="8" required></label>
        <v-btn class="mt-4" type="submit" :disabled="busy" color="primary">Сменить пароль</v-btn>
      </form>
    </v-card>
  </div>
</template>
