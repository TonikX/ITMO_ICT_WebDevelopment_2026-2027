<template>
  <v-container class="d-flex justify-center mt-10">
    <v-card width="420" class="pa-6">
      <h2 class="mb-4">Вход</h2>
      <v-text-field v-model="form.username" label="Логин" />
      <v-text-field v-model="form.password" label="Пароль" type="password" />
      <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>
      <v-btn color="#300571" block @click="submit" :loading="loading">Войти</v-btn>
    </v-card>
  </v-container>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { auth } from '@/stores/auth'

const router = useRouter()
const form = reactive({ username: '', password: '' })
const error = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''
  loading.value = true
  try {
    await auth.login(form.username, form.password)
    router.push('/ascents')
  } catch (e) {
    error.value = e.response?.data?.non_field_errors?.[0] || 'Ошибка входа'
  } finally {
    loading.value = false
  }
}
</script>