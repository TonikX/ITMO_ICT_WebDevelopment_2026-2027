<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuth } from '../stores/auth'
import { extractApiError } from '../api/client'

const route = useRoute()
const router = useRouter()
const { login } = useAuth()

const username = ref('')
const password = ref('')
const showPassword = ref(false)
const loading = ref(false)
const error = ref('')

const justRegistered = computed(() => route.query.registered === '1')

async function submitLogin() {
  error.value = ''
  if (!username.value.trim() || !password.value) {
    error.value = 'Введите логин и пароль.'
    return
  }

  loading.value = true
  try {
    await login(username.value.trim(), password.value)
    router.push({ name: 'home' })
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось выполнить вход. Проверьте логин и пароль.')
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
          <v-icon icon="mdi-domain" size="42" color="primary" class="mb-2" />
          <h1 class="text-h5 font-weight-bold">Вход в систему</h1>
          <div class="text-body-2 text-medium-emphasis">Администратор гостиницы</div>
        </div>

        <v-alert v-if="justRegistered" type="success" variant="tonal" density="compact" class="mb-4">
          Учётная запись создана. Теперь можно войти.
        </v-alert>

        <v-alert v-if="error" type="error" variant="tonal" density="compact" class="mb-4">
          {{ error }}
        </v-alert>

        <v-form @submit.prevent="submitLogin">
          <v-text-field
            v-model="username"
            label="Логин"
            prepend-inner-icon="mdi-account"
            variant="outlined"
            density="comfortable"
            autocomplete="username"
            class="mb-2"
            required
          />
          <v-text-field
            v-model="password"
            label="Пароль"
            :type="showPassword ? 'text' : 'password'"
            prepend-inner-icon="mdi-lock"
            :append-inner-icon="showPassword ? 'mdi-eye-off' : 'mdi-eye'"
            variant="outlined"
            density="comfortable"
            autocomplete="current-password"
            class="mb-3"
            required
            @click:append-inner="showPassword = !showPassword"
          />
          <v-btn type="submit" color="primary" block size="large" :loading="loading">
            Войти
          </v-btn>
        </v-form>

        <div class="text-center mt-4 text-body-2">
          Нет учётной записи?
          <router-link to="/register" class="text-primary font-weight-medium">
            Зарегистрироваться
          </router-link>
        </div>
      </v-card>
    </v-col>
  </v-row>
</template>