<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../stores/auth'
import { extractApiError } from '../api/client'

const router = useRouter()
const { register } = useAuth()

const username = ref('')
const email = ref('')
const password = ref('')
const showPassword = ref(false)
const loading = ref(false)
const error = ref('')

async function submitRegister() {
  error.value = ''
  if (!username.value.trim() || !password.value) {
    error.value = 'Логин и пароль обязательны.'
    return
  }

  loading.value = true
  try {
    await register({
      username: username.value.trim(),
      email: email.value.trim(),
      password: password.value,
    })
    router.push({ name: 'login', query: { registered: '1' } })
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось зарегистрировать пользователя.')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <v-row justify="center">
    <v-col cols="12" sm="8" md="5" lg="4">
      <v-card elevation="2" class="pa-6">
        <div class="text-center mb-5">
          <v-icon icon="mdi-account-plus" size="42" color="primary" class="mb-2" />
          <h1 class="text-h5 font-weight-bold">Регистрация</h1>
          <div class="text-body-2 text-medium-emphasis">Создание учётной записи администратора</div>
        </div>

        <v-alert v-if="error" type="error" variant="tonal" density="compact" class="mb-4">
          {{ error }}
        </v-alert>

        <v-form @submit.prevent="submitRegister">
          <v-text-field
            v-model="username"
            label="Логин"
            prepend-inner-icon="mdi-account"
            variant="outlined"
            density="comfortable"
            class="mb-2"
            required
          />
          <v-text-field
            v-model="email"
            label="Электронная почта"
            type="email"
            prepend-inner-icon="mdi-email"
            variant="outlined"
            density="comfortable"
            class="mb-2"
          />
          <v-text-field
            v-model="password"
            label="Пароль"
            :type="showPassword ? 'text' : 'password'"
            prepend-inner-icon="mdi-lock"
            :append-inner-icon="showPassword ? 'mdi-eye-off' : 'mdi-eye'"
            variant="outlined"
            density="comfortable"
            hint="Минимум 8 символов, не должен быть слишком простым"
            persistent-hint
            class="mb-4"
            required
            @click:append-inner="showPassword = !showPassword"
          />
          <v-btn type="submit" color="primary" block size="large" :loading="loading">
            Создать аккаунт
          </v-btn>
        </v-form>

        <div class="text-center mt-4 text-body-2">
          Уже есть аккаунт?
          <router-link to="/login" class="text-primary font-weight-medium">
            Войти
          </router-link>
        </div>
      </v-card>
    </v-col>
  </v-row>
</template>