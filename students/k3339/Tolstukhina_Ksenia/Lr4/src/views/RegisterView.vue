<template>
  <v-container class="d-flex justify-center mt-10">
    <v-card width="500" class="pa-6">
      <h2 class="mb-4">Регистрация</h2>
      <v-text-field v-model="form.username" label="Логин" />
      <v-text-field v-model="form.email" label="Email" type="email" />
      <v-text-field v-model="form.password" label="Пароль" type="password" />
      <v-text-field v-model="form.re_password" label="Повторите пароль" type="password" />
      <v-text-field v-model="form.fio" label="ФИО" />
      <v-select v-model="form.role" :items="roles" item-title="label" item-value="value" label="Роль" />
      <v-text-field v-model="form.club" label="Клуб" />
      <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>
      <v-btn color="#4F10AD" block @click="submit" :loading="loading">Зарегистрироваться</v-btn>
    </v-card>
  </v-container>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { auth } from '@/stores/auth'

const router = useRouter()
const roles = [
  { label: 'Администратор', value: 'admin' },
  { label: 'Участник', value: 'member' },
]
const form = reactive({ username: '', email: '', password: '', fio: '', role: 'member', club: '' })
const error = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''
  loading.value = true
  try {
    await auth.register({ ...form })
    router.push('/login')
  } catch (e) {
    const d = e.response?.data || {}
    error.value = Object.entries(d).map(([k, v]) => `${k}: ${v}`).join('; ') || 'Ошибка'
  } finally {
    loading.value = false
  }
}
</script>