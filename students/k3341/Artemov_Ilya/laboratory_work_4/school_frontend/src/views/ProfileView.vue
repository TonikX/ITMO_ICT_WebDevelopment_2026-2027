<script setup>
import { onMounted, reactive, ref } from 'vue'
import { errorText, request } from '../api'
import { loginNotice, setToken } from '../session'

const profile = ref(null)
const email = ref('')
const loginForm = reactive({ new_username: '', current_password: '' })
const passwordForm = reactive({ new_password: '', current_password: '' })
const repeatPassword = ref('')
const loading = ref(false)
const loadError = ref('')
const submitted = ref('')
const feedback = ref(null)

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    profile.value = await request('/auth/users/me/')
    email.value = profile.value.email
  } catch (error) {
    loadError.value = errorText(error)
  } finally {
    loading.value = false
  }
}
onMounted(load)

async function save(kind) {
  if (submitted.value) return
  feedback.value = null
  if (kind === 'password' && passwordForm.new_password !== repeatPassword.value) {
    feedback.value = { kind, error: 'Пароли должны совпадать.' }
    return
  }

  submitted.value = kind
  try {
    if (kind === 'email') {
      profile.value = await request('/auth/users/me/', { method: 'PATCH', body: { email: email.value } })
      email.value = profile.value.email
      feedback.value = { kind, text: 'Электронная почта сохранена.' }
    } else if (kind === 'login') {
      await request('/auth/users/set_username/', { method: 'POST', body: loginForm })
      profile.value.username = loginForm.new_username
      loginForm.new_username = ''
      loginForm.current_password = ''
      feedback.value = { kind, text: 'Логин изменён.' }
    } else {
      await request('/auth/users/set_password/', { method: 'POST', body: passwordForm })
      loginNotice.value = 'Пароль изменён. Войдите с новым паролем.'
      setToken(null)
    }
  } catch (error) {
    feedback.value = { kind, error: errorText(error) }
  } finally {
    submitted.value = ''
  }
}
</script>

<template>
  <div class="page-heading"><h1>Профиль</h1></div>
  <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка профиля" />
  <template v-else-if="loadError">
    <v-alert type="error" class="mb-3" role="alert">{{ loadError }}</v-alert>
    <v-btn @click="load">Повторить запрос</v-btn>
  </template>
  <template v-else-if="profile">
    <p class="mb-5">Вы вошли как <strong>{{ profile.username }}</strong></p>
    <div class="profile-grid">
      <v-card class="surface" rounded="lg" elevation="0">
        <v-card-text class="pa-5">
          <h2 class="mb-4">Электронная почта</h2>
          <form @submit.prevent="save('email')">
            <v-text-field v-model.trim="email" label="Электронная почта" type="email"
              autocomplete="email" :disabled="Boolean(submitted)" />
            <v-alert v-if="feedback?.kind === 'email'" :type="feedback.error ? 'error' : 'success'"
              class="form-error mb-4" :role="feedback.error ? 'alert' : 'status'">
              {{ feedback.error || feedback.text }}
            </v-alert>
            <v-btn type="submit" color="primary" :loading="submitted === 'email'"
              :disabled="Boolean(submitted)">Сохранить почту</v-btn>
          </form>
        </v-card-text>
      </v-card>
      <v-card class="surface" rounded="lg" elevation="0">
        <v-card-text class="pa-5">
          <h2 class="mb-4">Смена логина</h2>
          <form @submit.prevent="save('login')">
            <v-text-field v-model.trim="loginForm.new_username" label="Новый логин" autocomplete="username"
              maxlength="150" :disabled="Boolean(submitted)" required />
            <v-text-field v-model="loginForm.current_password" label="Текущий пароль для смены логина"
              type="password" autocomplete="current-password" :disabled="Boolean(submitted)" required />
            <v-alert v-if="feedback?.kind === 'login'" :type="feedback.error ? 'error' : 'success'"
              class="form-error mb-4" :role="feedback.error ? 'alert' : 'status'">
              {{ feedback.error || feedback.text }}
            </v-alert>
            <v-btn type="submit" color="primary" :loading="submitted === 'login'"
              :disabled="Boolean(submitted)">Изменить логин</v-btn>
          </form>
        </v-card-text>
      </v-card>
      <v-card class="surface" rounded="lg" elevation="0">
        <v-card-text class="pa-5">
          <h2 class="mb-4">Смена пароля</h2>
          <form @submit.prevent="save('password')">
            <v-text-field v-model="passwordForm.current_password" label="Текущий пароль для смены пароля"
              type="password" autocomplete="current-password" :disabled="Boolean(submitted)" required />
            <v-text-field v-model="passwordForm.new_password" label="Новый пароль"
              type="password" autocomplete="new-password" :disabled="Boolean(submitted)" required />
            <v-text-field v-model="repeatPassword" label="Повторите новый пароль"
              type="password" autocomplete="new-password" :disabled="Boolean(submitted)" required />
            <v-alert v-if="feedback?.kind === 'password'" type="error" class="form-error mb-4" role="alert">
              {{ feedback.error }}
            </v-alert>
            <v-btn type="submit" color="primary" :loading="submitted === 'password'"
              :disabled="Boolean(submitted)">Изменить пароль</v-btn>
          </form>
        </v-card-text>
      </v-card>
    </div>
  </template>
</template>
