<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { register } from '@/api/auth'
import { asApiError } from '@/api/http'
import ErrorAlert from '@/components/ErrorAlert.vue'
import FormField from '@/components/FormField.vue'
import type { ApiError, Credentials } from '@/types/api'

const router = useRouter()
const credentials = reactive<Credentials>({ username: '', password: '' })
const pending = ref(false)
const error = ref<ApiError | null>(null)

async function submit(event: PromiseLike<{ valid: boolean }>): Promise<void> {
  if (pending.value) return
  pending.value = true
  error.value = null
  try {
    if (!(await event).valid) return
    await register(credentials)
    await router.replace({ path: '/login', query: { registered: '1' } })
  } catch (problem) {
    error.value = asApiError(problem)
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <v-card class="auth-card" variant="flat" border>
    <h1>Регистрация</h1>
    <ErrorAlert :error="error" />
    <v-form novalidate @submit.prevent="submit">
      <FormField
        v-model="credentials.username"
        label="Логин"
        autocomplete="username"
        :errors="error?.fields.username"
        required
      />
      <FormField
        v-model="credentials.password"
        label="Пароль"
        autocomplete="new-password"
        type="password"
        :errors="error?.fields.password"
        required
      />
      <v-btn class="mt-2" block type="submit" color="primary" :disabled="pending" :loading="pending"
        >Создать аккаунт</v-btn
      >
    </v-form>
    <p class="auth-link"><RouterLink to="/login">Войти в аккаунт</RouterLink></p>
  </v-card>
</template>
