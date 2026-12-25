<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { user, api, setToken } from '../api'
const route = useRoute(),
  router = useRouter()
const profile = route.name === 'profile',
  register = route.name === 'register'
const username = ref(user.value?.username || ''),
  email = ref(user.value?.email || '')
const password = ref(''),
  current = ref(''),
  error = ref(''),
  notice = ref(''),
  busy = ref(false)
async function submit(changePassword = false) {
  busy.value = true
  error.value = notice.value = ''
  try {
    if (changePassword) {
      await api('/auth/users/set_password/', 'POST', {
        current_password: current.value,
        new_password: password.value,
      })
      current.value = password.value = ''
      notice.value = 'Пароль изменён'
    } else if (profile) {
      user.value = await api('/auth/users/me/', 'PATCH', { email: email.value })
      notice.value = 'Почта сохранена'
    } else {
      const credentials = { username: username.value, password: password.value }
      if (register) await api('/auth/users/', 'POST', { ...credentials, email: email.value })
      const data = await api('/auth/token/login/', 'POST', credentials)
      setToken(data.auth_token)
      const next = route.query.next
      await router.replace(typeof next === 'string' && /^\/[a-z]+$/.test(next) ? next : '/schedule')
    }
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>
<template>
  <div :class="profile ? 'profile' : 'welcome'">
    <div v-if="!profile" class="cover">
      <div class="brand"><span class="logo">З</span>Завуч школы</div>
      <img src="../school.svg" alt="" />
    </div>
    <div class="formcol">
      <h1 v-if="!profile">{{ register ? 'Регистрация' : 'Вход в систему' }}</h1>
      <form class="stack" @submit.prevent="submit()">
        <label
          >Логин<input v-model.trim="username" autocomplete="username" :disabled="profile" required
        /></label>
        <label v-if="register || profile"
          >Электронная почта<input v-model.trim="email" type="email" autocomplete="email" required
        /></label>
        <label v-if="!profile"
          >Пароль<input
            v-model="password"
            type="password"
            :autocomplete="register ? 'new-password' : 'current-password'"
            required
        /></label>
        <v-btn type="submit" :loading="busy">{{
          profile ? 'Сохранить почту' : register ? 'Зарегистрироваться' : 'Войти'
        }}</v-btn>
      </form>
      <form v-if="profile" class="stack" @submit.prevent="submit(true)">
        <h2>Смена пароля</h2>
        <label
          >Текущий пароль<input
            v-model="current"
            type="password"
            autocomplete="current-password"
            required
        /></label>
        <label
          >Новый пароль<input v-model="password" type="password" autocomplete="new-password" required
        /></label>
        <v-btn type="submit" :loading="busy">Изменить пароль</v-btn>
      </form>
      <p v-if="error" role="alert">{{ error }}</p>
      <p v-if="notice" role="status">{{ notice }}</p>
      <RouterLink
        v-if="!profile"
        :to="{ path: register ? '/login' : '/register', query: route.query }"
        >{{ register ? 'Вернуться ко входу' : 'Создать учётную запись' }}</RouterLink
      >
    </div>
  </div>
</template>
