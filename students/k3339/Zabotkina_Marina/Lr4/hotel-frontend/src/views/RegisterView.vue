<template>
  <v-row justify="center" class="mt-6">
    <v-col cols="12" sm="8" md="5" lg="4">
      <v-card class="kasumori-card pa-6">
        <div class="kasumori-brand-sub mb-1">KASUMORI • FOREST RESIDENCE</div>
        <h1 class="kasumori-page-title">Регистрация</h1>
        <hr class="kasumori-divider" />

        <v-alert
          v-if="errorMessage"
          variant="flat"
          class="kasumori-alert-error mb-4 text-body-2"
        >
          {{ errorMessage }}
        </v-alert>

        <v-alert
          v-if="successMessage"
          color="success"
          variant="tonal"
          class="mb-4 text-body-2"
        >
          {{ successMessage }}
        </v-alert>

        <v-form @submit.prevent="handleRegister">
          <div class="mb-4">
            <label class="kasumori-label">Логин (Username)</label>
            <v-text-field
              v-model="username"
              placeholder="admin_kasumori"
              variant="outlined"
              density="compact"
              single-line
              hide-details="auto"
              class="kasumori-input"
              required
            />
          </div>

          <div class="mb-4">
            <label class="kasumori-label">Электронная почта</label>
            <v-text-field
              v-model="email"
              type="email"
              placeholder="kate@gmail.com"
              variant="outlined"
              density="compact"
              single-line
              hide-details="auto"
              class="kasumori-input"
            />
          </div>

          <div class="mb-4">
            <label class="kasumori-label">Пароль</label>
            <v-text-field
              v-model="password"
              type="password"
              placeholder="Минимум 8 символов"
              variant="outlined"
              density="compact"
              single-line
              hide-details="auto"
              class="kasumori-input"
              required
            />
          </div>

          <div class="mb-6">
            <label class="kasumori-label">Подтверждение пароля</label>
            <v-text-field
              v-model="rePassword"
              type="password"
              placeholder="Повторите пароль"
              variant="outlined"
              density="compact"
              single-line
              hide-details="auto"
              class="kasumori-input"
              required
            />
          </div>

          <v-btn
            type="submit"
            block
            height="46"
            class="kasumori-btn"
            :loading="loading"
            :disabled="!username || !password || !rePassword"
          >
            Создать аккаунт
          </v-btn>
        </v-form>

        <hr class="kasumori-divider" />
        <div class="text-center" style="font-size: 13px; color: #75716B;">
          Уже есть аккаунт?
          <router-link to="/login" class="kasumori-link ml-1">Войти</router-link>
        </div>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { registerUser } from '@/services/auth'
import { formatApiError } from '@/services/api'

const router = useRouter()
const username = ref('')
const email = ref('')
const password = ref('')
const rePassword = ref('')
const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

async function handleRegister() {
  errorMessage.value = ''
  successMessage.value = ''

  if (password.value !== rePassword.value) {
    errorMessage.value = 'Ошибка: пароли не совпадают'
    return
  }

  loading.value = true
  try {
    await registerUser({
      username: username.value,
      email: email.value,
      password: password.value,
    })
    successMessage.value = 'Аккаунт создан! Перенаправление на страницу входа...'
    setTimeout(() => router.push('/login'), 1200)
  } catch (err) {
    errorMessage.value = formatApiError(err)
  } finally {
    loading.value = false
  }
}
</script>