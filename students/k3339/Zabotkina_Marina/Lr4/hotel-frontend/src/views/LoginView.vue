<template>
  <v-row justify="center" class="mt-6">
    <v-col cols="12" sm="8" md="5" lg="4">
      <v-card class="kasumori-card pa-6">
        <div class="kasumori-brand-sub mb-1">KASUMORI • FOREST RESIDENCE</div>
        <h1 class="kasumori-page-title">Вход в систему</h1>
        <hr class="kasumori-divider" />

        <v-alert
          v-if="errorMessage"
          variant="flat"
          class="kasumori-alert-error mb-4 text-body-2"
        >
          {{ errorMessage }}
        </v-alert>

        <v-form @submit.prevent="handleLogin">
          <div class="mb-4">
            <label class="kasumori-label">Логин (Username)</label>
            <v-text-field
              v-model="username"
              placeholder="Введите логин"
              variant="outlined"
              density="compact"
              single-line
              hide-details="auto"
              class="kasumori-input"
              required
            />
          </div>

          <div class="mb-6">
            <label class="kasumori-label">Пароль</label>
            <v-text-field
              v-model="password"
              type="password"
              placeholder="Введите пароль"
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
            :disabled="!username || !password"
          >
            Войти в панель
          </v-btn>
        </v-form>

        <hr class="kasumori-divider" />
        <div class="text-center" style="font-size: 13px; color: #75716B;">
          Нет учётной записи?
          <router-link to="/register" class="kasumori-link ml-1">Зарегистрироваться</router-link>
        </div>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { loginUser } from '@/services/auth'
import { formatApiError } from '@/services/api'

const router = useRouter()
const username = ref('')
const password = ref('')
const loading = ref(false)
const errorMessage = ref('')

async function handleLogin() {
  errorMessage.value = ''
  loading.value = true
  try {
    await loginUser(username.value, password.value)
    router.push('/')
  } catch (err) {
    errorMessage.value = formatApiError(err)
  } finally {
    loading.value = false
  }
}
</script>