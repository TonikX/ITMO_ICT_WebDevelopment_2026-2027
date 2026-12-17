<template>
  <AuthLayout title="Вход">
    <v-form ref="formRef" @submit.prevent="submit">
      <v-alert v-if="error" type="error" variant="tonal" density="compact" class="mb-4">{{ error }}</v-alert>
      <v-text-field
        v-model="form.username"
        label="Имя пользователя"
        prepend-inner-icon="mdi-account"
        autocomplete="username"
        :rules="[required]"
      />
      <v-text-field
        v-model="form.password"
        label="Пароль"
        prepend-inner-icon="mdi-lock"
        :type="showPassword ? 'text' : 'password'"
        :append-inner-icon="showPassword ? 'mdi-eye-off' : 'mdi-eye'"
        autocomplete="current-password"
        :rules="[required]"
        @click:append-inner="showPassword = !showPassword"
      />
      <v-btn type="submit" color="primary" size="large" block :loading="loading">Войти</v-btn>
    </v-form>
    <template #footer>
      Нет учётной записи? <router-link to="/register">Зарегистрироваться</router-link>
    </template>
  </AuthLayout>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AuthLayout from '@/components/AuthLayout.vue'
import { useAuthStore } from '@/stores/auth'
import { required } from '@/composables/useForm'
import { errorMessage } from '@/api/errors'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const formRef = ref(null)
const form = reactive({ username: '', password: '' })
const loading = ref(false)
const error = ref('')
const showPassword = ref(false)

async function submit() {
  const { valid } = await formRef.value.validate()
  if (!valid) return
  loading.value = true
  error.value = ''
  try {
    await auth.login(form)
    router.push(route.query.next || '/')
  } catch (e) {
    error.value = e.response?.status === 400
      ? 'Неверное имя пользователя или пароль.'
      : errorMessage(e)
  } finally {
    loading.value = false
  }
}
</script>
