<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'

const router = useRouter()
const username = ref('')
const email = ref('')
const password = ref('')
const repeatedPassword = ref('')
const error = ref('')
const pending = ref(false)

async function register() {
  error.value = ''
  if (password.value !== repeatedPassword.value) {
    error.value = 'Пароли не совпадают.'
    return
  }

  pending.value = true
  try {
    await api('/auth/users/', {
      method: 'POST',
      data: { username: username.value.trim(), email: email.value.trim(), password: password.value },
    })
    await router.replace({ path: '/login', query: { registered: '1' } })
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <main class="register">
    <VCard class="register-card" color="surface" rounded="xl" elevation="0">
      <h1>Регистрация</h1>
      <p class="subtitle">Учётная запись пациента</p>

      <form class="register-form" @submit.prevent="register">
        <VTextField v-model="username" label="Логин" autocomplete="username" variant="outlined" color="secondary" hide-details required />
        <VTextField v-model="email" label="Электронная почта" type="email" autocomplete="email" variant="outlined" color="secondary" hide-details required />
        <VTextField v-model="password" label="Пароль" type="password" autocomplete="new-password" variant="outlined" color="secondary" hide-details required />
        <VTextField v-model="repeatedPassword" label="Подтверждение пароля" type="password" autocomplete="new-password" variant="outlined" color="secondary" hide-details required />

        <VBtn type="submit" color="primary" size="large" :loading="pending" block>
          Зарегистрироваться
        </VBtn>

        <p v-if="error" role="alert">{{ error }}</p>
      </form>

      <VBtn to="/login" variant="text" color="secondary" class="mt-4" block>
        Уже есть аккаунт? Войти
      </VBtn>
    </VCard>
  </main>
</template>

<style scoped>
.register {
  min-height: 100dvh;
  display: grid;
  place-items: center;
  padding: 24px;
}

.register-card {
  width: min(100%, 420px);
  padding: 32px;
  border: 1px solid #30303a;
}

h1 {
  margin: 0 0 4px;
  font-size: 28px;
}

.subtitle {
  color: #a6a6b3;
}

.register-form {
  display: grid;
  gap: 16px;
  margin-top: 24px;
}
</style>