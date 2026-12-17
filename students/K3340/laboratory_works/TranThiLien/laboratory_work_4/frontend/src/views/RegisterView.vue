<template>
  <AuthLayout title="Регистрация библиотекаря">
    <v-form ref="formRef" @submit.prevent="submit">
      <v-alert v-if="error" type="error" variant="tonal" density="compact" class="mb-4">{{ error }}</v-alert>
      <v-text-field
        v-model="form.username"
        label="Имя пользователя"
        prepend-inner-icon="mdi-account"
        autocomplete="username"
        :rules="[required]"
        :error-messages="errors.username"
      />
      <v-text-field
        v-model="form.email"
        label="Email"
        type="email"
        prepend-inner-icon="mdi-email"
        autocomplete="email"
        :error-messages="errors.email"
      />
      <v-text-field
        v-model="form.password"
        label="Пароль"
        type="password"
        prepend-inner-icon="mdi-lock"
        autocomplete="new-password"
        hint="Не менее 8 символов, не только цифры"
        :rules="[required]"
        :error-messages="errors.password"
      />
      <v-text-field
        v-model="form.password2"
        label="Повторите пароль"
        type="password"
        prepend-inner-icon="mdi-lock-check"
        autocomplete="new-password"
        :rules="[required, (v) => v === form.password || 'Пароли не совпадают']"
      />
      <v-btn type="submit" color="primary" size="large" block :loading="loading">Зарегистрироваться</v-btn>
    </v-form>
    <template #footer>
      Уже есть учётная запись? <router-link to="/login">Войти</router-link>
    </template>
  </AuthLayout>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import AuthLayout from '@/components/AuthLayout.vue'
import { useAuthStore } from '@/stores/auth'
import { useNotifyStore } from '@/stores/notify'
import { required } from '@/composables/useForm'
import { errorMessage, fieldErrors } from '@/api/errors'

const auth = useAuthStore()
const notify = useNotifyStore()
const router = useRouter()

const formRef = ref(null)
const form = reactive({ username: '', email: '', password: '', password2: '' })
const errors = ref({})
const error = ref('')
const loading = ref(false)

async function submit() {
  const { valid } = await formRef.value.validate()
  if (!valid) return
  loading.value = true
  error.value = ''
  errors.value = {}
  try {
    await auth.register(form)
    notify.success('Учётная запись создана')
    router.push('/')
  } catch (e) {
    errors.value = fieldErrors(e)
    if (!Object.keys(errors.value).length) error.value = errorMessage(e)
  } finally {
    loading.value = false
  }
}
</script>
