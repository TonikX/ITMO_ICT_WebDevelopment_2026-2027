<script setup>
import { ref, watch } from 'vue'
import { request } from './api'

const emit = defineEmits(['signed-in'])
const mode = ref('login')
const username = ref('')
const email = ref('')
const password = ref('')
const busy = ref(false)
const error = ref('')
const notice = ref('')

watch(mode, () => {
  error.value = ''
  password.value = ''
})

async function submit() {
  busy.value = true
  error.value = ''
  notice.value = ''
  const credentials = { username: username.value, password: password.value }
  try {
    if (mode.value === 'register') {
      await request('/auth/users/', { method: 'POST', body: { ...credentials, email: email.value } })
      mode.value = 'login'
      notice.value = 'Аккаунт создан. Войдите с новым паролем.'
    } else {
      const { auth_token: token } = await request('/auth/token/login/', {
        method: 'POST',
        body: credentials,
      })
      const profile = await request('/auth/users/me/', { token })
      emit('signed-in', token, profile)
    }
  } catch (reason) {
    error.value = reason.message
  } finally {
    password.value = ''
    busy.value = false
  }
}
</script>

<template>
  <section class="access-layout" aria-labelledby="access-heading">
    <div class="access-heading">
      <h1 id="access-heading">{{ mode === 'login' ? 'Вход в систему' : 'Создание аккаунта' }}</h1>
      <p>Рабочий кабинет завуча</p>
    </div>

    <v-card class="form-card" variant="outlined" rounded="xl">
      <v-tabs v-model="mode" aria-label="Доступ к аккаунту" color="primary" grow>
        <v-tab value="login" :disabled="busy" :ripple="false">Вход</v-tab>
        <v-tab value="register" :disabled="busy" :ripple="false">Регистрация</v-tab>
      </v-tabs>
      <v-card-text>
        <v-alert v-if="error" class="mb-5" type="error" variant="tonal" role="alert">{{ error }}</v-alert>
        <v-alert v-if="notice" class="mb-5" type="success" variant="tonal" role="status">{{ notice }}</v-alert>
        <form @submit.prevent="submit">
          <v-text-field
            v-model="username" label="Имя пользователя" name="username"
            autocomplete="username" required
          />
          <v-text-field
            v-if="mode === 'register'" v-model="email" label="Электронная почта"
            type="email" name="email" autocomplete="email"
          />
          <v-text-field
            v-model="password" label="Пароль" type="password" name="password"
            :autocomplete="mode === 'login' ? 'current-password' : 'new-password'" required
          />
          <v-btn type="submit" color="primary" block :loading="busy">
            {{ mode === 'login' ? 'Войти' : 'Создать аккаунт' }}
          </v-btn>
        </form>
      </v-card-text>
    </v-card>
  </section>
</template>
