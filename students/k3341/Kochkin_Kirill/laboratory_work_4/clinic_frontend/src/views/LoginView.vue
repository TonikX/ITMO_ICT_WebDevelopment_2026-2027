<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { signIn } from '../session'

const route = useRoute()
const router = useRouter()
const username = ref('')
const password = ref('')
const error = ref('')
const pending = ref(false)

async function login() {
  pending.value = true
  error.value = ''
  try {
    await signIn({ username: username.value.trim(), password: password.value })
    const redirect = route.query.redirect
    const target = typeof redirect === 'string' && redirect.startsWith('/') && !redirect.startsWith('//')
      ? redirect
      : '/appointments'
    await router.replace(target)
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <main class="login">
    <VCard class="login-card" color="surface" rounded="xl" elevation="0">
      <h1>Вход в клинику</h1>
      <p v-if="route.query.registered" role="status">Учётная запись создана. Войдите в кабинет.</p>

      <form class="login-form" @submit.prevent="login">
        <VTextField
            v-model="username"
            label="Логин"
            name="username"
            autocomplete="username"
            variant="outlined"
            color="secondary"
            hide-details
            required
        />

        <VTextField
            v-model="password"
            label="Пароль"
            name="password"
            type="password"
            autocomplete="current-password"
            variant="outlined"
            color="secondary"
            hide-details
            required
        />

        <p v-if="error" role="alert">{{ error }}</p>

        <VBtn type="submit" color="primary" size="large" :loading="pending" block>
          Войти
        </VBtn>
      </form>

      <VBtn to="/register" variant="text" color="secondary" class="mt-4" block>
        Создать аккаунт
      </VBtn>
    </VCard>
  </main>
</template>

<style scoped>
.login {
  min-height: 100dvh;
  display: grid;
  place-items: center;
  padding: 24px;
}

.login-card {
  width: min(100%, 420px);
  padding: 32px;
  border: 1px solid #30303a;
}

h1 {
  margin: 0 0 4px;
  font-size: 28px;
}

p {
  margin: 0;
  color: #a6a6b3;
}

.login-form {
  display: grid;
  gap: 16px;
  margin-top: 24px;
}
</style>