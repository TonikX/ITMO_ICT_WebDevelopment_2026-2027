<template>
  <v-main class="auth-bg">
    <v-container class="fill-height d-flex align-center justify-center py-8">
      <v-row justify="center" class="w-100">
        <v-col cols="12" sm="9" md="6" lg="4">
          <v-card elevation="3" rounded="xl" class="pa-6 pa-sm-8">
            <div class="text-center mb-6">
              <v-avatar color="primary" size="56" rounded="xl" class="mb-3">
                <v-icon icon="mdi-library" size="30" color="white" />
              </v-avatar>
              <h1 class="text-h5 font-weight-bold text-primary">
                ИС Библиотека
              </h1>
              <p class="text-body-2 text-medium-emphasis mt-1">
                Авторизация в информационной системе
              </p>
            </div>

            <v-alert
              v-if="errorText"
              type="error"
              variant="tonal"
              density="compact"
              class="mb-4"
              closable
              @click:close="errorText = ''"
            >
              {{ errorText }}
            </v-alert>

            <v-form ref="formRef" @submit.prevent="handleSubmit">
              <v-text-field
                v-model.trim="username"
                label="Логин"
                prepend-inner-icon="mdi-account-outline"
                autocomplete="username"
                :rules="[rules.required]"
                class="mb-2"
                required
              />

              <v-text-field
                v-model="password"
                label="Пароль"
                prepend-inner-icon="mdi-lock-outline"
                :type="showPassword ? 'text' : 'password'"
                :append-inner-icon="showPassword ? 'mdi-eye-off' : 'mdi-eye'"
                autocomplete="current-password"
                :rules="[rules.required]"
                class="mb-4"
                required
                @click:append-inner="showPassword = !showPassword"
              />

              <v-btn
                type="submit"
                color="primary"
                size="large"
                block
                :loading="auth.loading"
                prepend-icon="mdi-login"
              >
                Войти
              </v-btn>
            </v-form>

            <div class="text-center mt-5">
              <span class="text-body-2 text-medium-emphasis">
                Нет учётной записи?
              </span>
              <router-link
                to="/register"
                class="text-body-2 font-weight-medium text-primary text-decoration-none ml-1"
              >
                Зарегистрироваться
              </router-link>
            </div>
          </v-card>

          <v-card variant="tonal" color="primary" rounded="xl" class="mt-4 pa-4">
            <div class="d-flex align-center mb-2">
              <v-icon icon="mdi-information-outline" size="18" class="mr-2" />
              <span class="text-subtitle-2 font-weight-bold">
                Демо-аккаунты для проверки
              </span>
            </div>
            <div class="d-flex flex-column ga-2">
              <div class="d-flex align-center justify-space-between flex-wrap ga-2">
                <div class="text-body-2">
                  <strong>Библиотекарь:</strong>
                  <code>librarian</code> / <code>lib12345</code>
                </div>
                <v-btn
                  size="x-small"
                  variant="outlined"
                  color="primary"
                  @click="fillDemo('librarian', 'lib12345')"
                >
                  Подставить
                </v-btn>
              </div>
              <div class="d-flex align-center justify-space-between flex-wrap ga-2">
                <div class="text-body-2">
                  <strong>Читатель:</strong>
                  <code>ivanov</code> / <code>reader123</code>
                </div>
                <v-btn
                  size="x-small"
                  variant="outlined"
                  color="primary"
                  @click="fillDemo('ivanov', 'reader123')"
                >
                  Подставить
                </v-btn>
              </div>
            </div>
          </v-card>
        </v-col>
      </v-row>
    </v-container>
  </v-main>
</template>

<script setup>
/**
 * Экран входа в систему (POST /auth/token/login/ и GET /auth/users/me/).
 * После успешной авторизации перенаправляет на запрошенный маршрут или каталог книг.
 */
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { extractErrorMessage } from '../api/client'
import { useAuthStore } from '../stores/auth'
import { useNotifyStore } from '../stores/notify'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const notify = useNotifyStore()

const formRef = ref(null)
const username = ref('')
const password = ref('')
const showPassword = ref(false)
const errorText = ref('')

const rules = {
  required: (v) => Boolean(v && String(v).trim()) || 'Обязательное поле',
}

function fillDemo(login, pass) {
  username.value = login
  password.value = pass
  errorText.value = ''
}

async function handleSubmit() {
  const { valid } = await formRef.value.validate()
  if (!valid) return

  errorText.value = ''
  try {
    await auth.login(username.value, password.value)
    notify.success(`Добро пожаловать, ${auth.fullName}!`)
    const redirect =
      typeof route.query.redirect === 'string' && route.query.redirect.startsWith('/')
        ? route.query.redirect
        : '/books'
    router.push(redirect)
  } catch (err) {
    errorText.value = extractErrorMessage(err)
    notify.error(err)
  }
}
</script>

<style scoped>
.auth-bg {
  min-height: 100vh;
  background: linear-gradient(135deg, #eef2f7 0%, #dce6f2 100%);
}
</style>
