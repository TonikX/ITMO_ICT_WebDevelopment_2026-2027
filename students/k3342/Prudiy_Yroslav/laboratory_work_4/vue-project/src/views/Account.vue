<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, session, setToken, message } from '../api'

const route = useRoute(), router = useRouter()
const profile = route.name === 'profile', register = route.name === 'register'
const username = ref(''), email = ref(''), password = ref(''), nextPassword = ref(''), repeat = ref('')
const loginPassword = ref('')
const error = ref(''), busy = ref(false)
watch(() => session.user, user => {
  if (user && profile) { username.value = user.username; email.value = user.email }
}, { immediate:true })
async function submit(changePassword = false) {
  if (busy.value) return
  error.value = ''
  if ((register || changePassword) && repeat.value !== (register ? password.value : nextPassword.value)) {
    error.value = 'Пароли не совпадают'
    return
  }
  busy.value = true
  try {
    if (changePassword) {
      await api.post('/auth/users/set_password/', { current_password:password.value, new_password:nextPassword.value })
      password.value = nextPassword.value = repeat.value = ''
      session.notice = 'Пароль изменён'
    } else if (profile) {
      if (username.value !== session.user.username) {
        await api.post('/auth/users/set_username/', { new_username:username.value, current_password:loginPassword.value })
        session.user.username = username.value
        loginPassword.value = ''
        session.notice = 'Логин обновлён'
      }
      session.user = await api.patch('/auth/users/me/', { email:email.value })
      session.notice = 'Данные сохранены'
    } else if (register) {
      await api.post('/auth/users/', { username:username.value, email:email.value, password:password.value })
      session.notice = 'Учётная запись создана. Войдите в систему.'
      await router.replace('/login')
    } else {
      const result = await api.post('/auth/token/login/', { username:username.value, password:password.value })
      setToken(result.auth_token)
      const next = route.query.next
      await router.replace(typeof next === 'string' && /^\/(?!\/)/.test(next) ? next : '/')
    }
  } catch (e) { error.value = message(e) }
  finally { busy.value = false }
}
</script>
<template>
  <v-alert v-if="profile && error" class="mb-4" type="error" variant="tonal">{{ error }}</v-alert>
  <div :class="profile ? 'dual' : 'auth'">
    <v-card class="panel">
      <h2>{{ profile ? 'Данные сотрудника' : register ? 'Регистрация' : 'Вход в библиотеку' }}</h2>
      <form class="stack" @submit.prevent="submit()">
        <v-text-field v-model.trim="username" label="Логин" autocomplete="username"  required/>
        <v-text-field v-if="profile && username!==session.user?.username" v-model="loginPassword" label="Пароль для смены логина" type="password" autocomplete="current-password" required/>
        <v-text-field v-if="profile || register" v-model.trim="email" type="email" label="Электронная почта" autocomplete="email" required/>
        <v-text-field v-if="!profile" v-model="password" type="password" label="Пароль" :autocomplete="register?'new-password':'current-password'" required/>
        <v-text-field v-if="register" v-model="repeat" type="password" autocomplete="new-password" label="Повторите пароль" required/>
        <v-alert v-if="!profile && error" type="error" variant="tonal">{{ error }}</v-alert>
        <v-btn type="submit" color="primary" size="large" :loading="busy">{{ profile?'Сохранить':register?'Создать аккаунт':'Войти' }}</v-btn>
        <v-btn v-if="!profile" variant="text" :to="register?'/login':'/register'">{{ register?'Уже есть аккаунт? Войти':'Зарегистрироваться' }}</v-btn>
      </form>
    </v-card>
    <v-card v-if="profile" class="panel">
      <h2>Смена пароля</h2>
      <form class="stack" @submit.prevent="submit(true)">
        <v-text-field v-model="password" label="Текущий пароль" type="password" autocomplete="current-password" required/>
        <v-text-field v-model="nextPassword" label="Новый пароль" type="password" autocomplete="new-password" required/>
        <v-text-field v-model="repeat" label="Повторите пароль" type="password" autocomplete="new-password" required/>
        <v-btn type="submit" color="primary" size="large" :loading="busy">Изменить пароль</v-btn>
      </form>
    </v-card>
  </div>
</template>
