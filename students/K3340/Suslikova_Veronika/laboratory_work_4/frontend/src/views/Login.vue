<template>
  <v-card max-width="420" class="mx-auto mt-10 pa-4" :title="first ? 'Первый вход' : 'Вход'">
    <v-form @submit.prevent="submit">
      <v-text-field v-model="f.username" label="Логин (emp5, cust3)" />
      <v-text-field v-if="first" v-model="f.code" label="Код активации от администратора" />
      <v-text-field v-model="f.password" type="password" :label="first ? 'Придумайте пароль' : 'Пароль'" />
      <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>
      <v-btn type="submit" color="primary" block>{{ first ? 'Задать пароль и войти' : 'Войти' }}</v-btn>
      <v-btn variant="text" block @click="first = !first">{{ first ? 'У меня есть пароль' : 'Первый вход' }}</v-btn>
    </v-form>
  </v-card>
</template>
<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, errorText } from '@/api'
const router = useRouter(), first = ref(false), error = ref('')
const f = reactive({ username: '', password: '', code: '' })
async function submit() {
  error.value = ''
  try {
    if (first.value) await api.post('/api/activate/', f)
    const { data } = await api.post('/auth/token/login/', { username: f.username, password: f.password })
    localStorage.setItem('token', data.auth_token)
    router.push('/')
  } catch (e) { error.value = errorText(e) }
}
</script>
