<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { api, errorText } from '../api'
import { login } from '../auth'

const props = defineProps({ register: Boolean })
const route = useRoute(), router = useRouter()
const username = ref(''), email = ref(''), password = ref(''), repeat = ref('')
const saving = ref(false), error = ref('')
async function submit() {
  if (saving.value) return
  if (props.register && password.value !== repeat.value) { error.value = 'Пароли не совпадают.'; return }
  saving.value = true; error.value = ''
  try {
    if (props.register) await api.post('/auth/users/', { username:username.value.trim(), email:email.value, password:password.value })
    await login(username.value.trim(), password.value)
    const next = route.query.next
    await router.replace(typeof next === 'string' && next.startsWith('/') && !next.startsWith('//') ? next : '/library')
  } catch (e) { error.value = errorText(e) } finally { saving.value = false }
}
</script>
<template>
  <div class="form-box">
    <div class="page-heading"><div><h1>{{ register ? 'Создать аккаунт' : 'Вход' }}</h1>
      <p class="subtitle">{{ register ? 'Начните собирать свою коллекцию игр.' : 'Войдите, чтобы управлять личной библиотекой.' }}</p></div></div>
    <div class="panel">
      <form @submit.prevent="submit">
        <v-text-field v-model="username" label="Имя пользователя" required autocomplete="username" />
        <v-text-field v-if="register" v-model="email" label="Email" type="email" required autocomplete="email" />
        <v-text-field v-model="password" label="Пароль" type="password" required :autocomplete="register?'new-password':'current-password'" />
        <v-text-field v-if="register" v-model="repeat" label="Повторите пароль" type="password" required autocomplete="new-password" />
        <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
        <v-btn type="submit" color="primary" block :loading="saving">{{ register?'Зарегистрироваться':'Войти' }}</v-btn>
      </form>
      <p class="mt-5 text-center" v-if="register">Уже есть аккаунт? <RouterLink :to="{name:'login',query:$route.query}">Войти</RouterLink></p>
      <p class="mt-5 text-center" v-else>Нет аккаунта? <RouterLink :to="{name:'register',query:$route.query}">Зарегистрироваться</RouterLink></p>
    </div>
  </div>
</template>
