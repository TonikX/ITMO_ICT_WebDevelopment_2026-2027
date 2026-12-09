<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { login, session } from '../session.js'
import { messageForError, save } from '../api.js'

const props = defineProps({ registration: Boolean })
const user = ref('')
const email = ref('')
const password = ref('')
const confirmation = ref('')
const busy = ref(false)
const error = ref('')
const router = useRouter()
const route = useRoute()

async function submit() {
  error.value = ''
  if (props.registration && password.value !== confirmation.value) {
    error.value = 'Пароли должны совпадать.'
    return
  }
  busy.value = true
  try {
    if (props.registration) {
      await save('post', 'auth/users/', { username: user.value.trim(), email: email.value.trim(), password: password.value }, { anonymous: true })
      session.notice = 'Учётная запись создана. Доступ появится после назначения роли администратором.'
      await router.push('/login')
    } else {
      await login(user.value.trim(), password.value)
      session.notice = ''
      const path = route.query.next
      const safe = typeof path === 'string' && path.startsWith('/') && !path.startsWith('//')
      await router.replace(safe && !router.resolve(path).meta.public ? path : '/')
    }
  } catch (problem) {
    error.value = messageForError(problem, { username: 'Имя пользователя', email: 'Почта', password: 'Пароль' })
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <v-card class="panel auth-box">
    <h1>{{ registration ? 'Регистрация' : 'Вход в библиотеку' }}</h1>
    <p class="subtitle">{{ registration ? 'Учётная запись сотрудника' : 'Рабочее место библиотекаря' }}</p>
    <v-alert v-if="session.notice" type="info" variant="tonal" class="mb-4">{{ session.notice }}</v-alert>
    <form @submit.prevent="submit">
      <fieldset :disabled="busy" style="border: 0; display: grid; gap: 12px">
        <label class="field">Имя пользователя<input v-model="user" autocomplete="username" maxlength="150" required></label>
        <label v-if="registration" class="field">Электронная почта<input v-model="email" type="email" autocomplete="email" maxlength="254" required></label>
        <label class="field">Пароль<input v-model="password" type="password" :autocomplete="registration ? 'new-password' : 'current-password'" required :minlength="registration ? 8 : undefined"></label>
        <label v-if="registration" class="field">Подтвердите пароль<input v-model="confirmation" type="password" autocomplete="new-password" minlength="8" required></label>
        <v-alert v-if="error" type="error" variant="tonal" class="error">{{ error }}</v-alert>
        <v-btn color="primary" type="submit" :loading="busy">{{ registration ? 'Создать учётную запись' : 'Войти' }}</v-btn>
      </fieldset>
    </form>
    <RouterLink class="d-block mt-4" :to="registration ? '/login' : '/register'">{{ registration ? 'Ко входу' : 'Создать учётную запись' }}</RouterLink>
  </v-card>
</template>
