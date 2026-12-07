<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { PawPrint } from '@lucide/vue'
import { api, setToken } from '../api.js'

const props = defineProps({ register: Boolean })
const router = useRouter()
const form = reactive({ username: '', password: '', email: '', confirmation: '' })
const busy = ref(false)
const error = ref('')

async function submit() {
  error.value = ''
  if (props.register && form.password !== form.confirmation) {
    error.value = 'Пароли не совпадают.'
    return
  }
  busy.value = true
  const credentials = { username: form.username.trim(), password: form.password }
  try {
    if (props.register) {
      await api('auth/users/', {
        method: 'POST', authenticated: false, body: { ...credentials, email: form.email.trim() },
      })
      await router.push({ path: '/login', query: { registered: '1' } })
    } else {
      const session = await api('auth/token/login/', { method: 'POST', authenticated: false, body: credentials })
      setToken(session.auth_token)
      await router.replace('/animals')
    }
  } catch (failure) {
    error.value = failure.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <main class="auth-layout">
    <div class="auth-photo" aria-hidden="true"></div>
    <div class="auth-content">
      <section class="auth-form">
        <div class="brand mb-8">
          <span class="brand-mark"><PawPrint :size="21" aria-hidden="true" /></span>
          <span>Северный сад<small>Учёт зоопарка</small></span>
        </div>
        <h1>{{ register ? 'Создать аккаунт' : 'Вход в систему' }}</h1>
        <p class="muted mt-2 mb-6">{{ register ? 'Зарегистрируйтесь, чтобы открыть рабочие разделы.' : 'Войдите, чтобы работать с реестром зоопарка.' }}</p>
        <v-alert v-if="$route.query.registered && !register" type="success" variant="tonal" class="mb-4">
          Аккаунт создан. Войдите с новым логином и паролем.
        </v-alert>
        <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>
        <form @submit.prevent="submit">
          <v-text-field v-model="form.username" label="Имя пользователя" required maxlength="150" autocomplete="username" />
          <v-text-field v-if="register" v-model="form.email" label="Электронная почта" type="email" autocomplete="email" />
          <v-text-field
            v-model="form.password" label="Пароль" type="password" required
            :autocomplete="register ? 'new-password' : 'current-password'" :minlength="register ? 8 : undefined"
          />
          <v-text-field
            v-if="register" v-model="form.confirmation" label="Повторите пароль" type="password"
            required autocomplete="new-password"
          />
          <v-btn type="submit" color="primary" size="large" block :loading="busy">{{ register ? 'Зарегистрироваться' : 'Войти' }}</v-btn>
        </form>
        <p class="mt-5 auth-switch">
          {{ register ? 'Уже есть аккаунт?' : 'Первый вход?' }}
          <RouterLink :to="register ? '/login' : '/register'">{{ register ? 'Войти' : 'Создать аккаунт' }}</RouterLink>
        </p>
      </section>
    </div>
  </main>
</template>
