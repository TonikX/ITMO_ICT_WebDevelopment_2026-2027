<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { asApiError } from '@/api/http'
import ErrorAlert from '@/components/ErrorAlert.vue'
import FormField from '@/components/FormField.vue'
import { useAuth } from '@/composables/useAuth'
import type { ApiError, Credentials } from '@/types/api'

const route = useRoute()
const router = useRouter()
const { signIn } = useAuth()
const credentials = reactive<Credentials>({ username: '', password: '' })
const pending = ref(false)
const error = ref<ApiError | null>(null)

async function submit(event: PromiseLike<{ valid: boolean }>): Promise<void> {
  if (pending.value) return
  pending.value = true
  error.value = null
  try {
    if (!(await event).valid) return
    await signIn(credentials)
    await router.replace('/authors')
  } catch (problem) {
    error.value = asApiError(problem)
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <v-card class="auth-card" variant="flat" border>
    <h1>Вход</h1>
    <v-alert
      v-if="route.query.registered === '1'"
      class="mb-5"
      type="success"
      :icon="false"
      variant="tonal"
      role="status"
    >
      Аккаунт создан. Войдите с новым логином и паролем.
    </v-alert>
    <v-alert
      v-if="route.query.session === 'expired'"
      class="mb-5"
      type="warning"
      :icon="false"
      variant="tonal"
      role="status"
    >
      Сеанс завершён. Войдите снова.
    </v-alert>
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
        autocomplete="current-password"
        type="password"
        :errors="error?.fields.password"
        required
      />
      <v-btn class="mt-2" block type="submit" color="primary" :disabled="pending" :loading="pending"
        >Войти</v-btn
      >
    </v-form>
    <p class="auth-link"><RouterLink to="/register">Зарегистрироваться</RouterLink></p>
  </v-card>
</template>
