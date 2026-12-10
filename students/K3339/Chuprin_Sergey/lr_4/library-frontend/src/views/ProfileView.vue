<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

import api from '../api'
import { useAuthStore } from '../stores/auth'
import { getApiError } from '../utils/apiErrors'

const router = useRouter()
const auth = useAuthStore()

const username = ref('')
const email = ref('')

const currentPassword = ref('')
const newPassword = ref('')
const repeatPassword = ref('')

const error = ref('')
const success = ref('')

const loading = ref(true)
const profileLoaded = ref(false)
const saving = ref(false) // сохранены ли данные профиля
const changingPassword = ref(false) // меняем ли пароль в момент

async function loadProfile() {
  loading.value = true
  error.value = ''

  try {
    const response = await api.get('auth/users/me/')

    username.value = response.data.username
    email.value = response.data.email

    profileLoaded.value = true
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    loading.value = false
  }
}


async function updateProfile() {
  error.value = ''
  success.value = ''
  saving.value = true

  try {
    const response = await api.patch('auth/users/me/', {
      email: email.value,
    })

    email.value = response.data.email
    success.value = 'Данные успешно сохранены'
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    saving.value = false
  }
}

async function changePassword() {
  error.value = ''
  success.value = ''

  if (newPassword.value !== repeatPassword.value) {
    error.value = 'Новые пароли не совпадают'
    return
  }

  changingPassword.value = true

  try {
    await api.post('auth/users/set_password/', {
      current_password: currentPassword.value,
      new_password: newPassword.value,
    })

    try {
      await auth.logout()
    } catch (e) {
      console.warn('Ошибка завершения сессии', e)
    }

    router.push({
      name: 'login',
      query: { passwordChanged: '1' },
    })
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    changingPassword.value = false
  }
}

onMounted(loadProfile)
</script>

<template>
  <v-container>
    <h1 class="mb-6">Личный кабинет</h1>

    <v-alert
      v-if="error"
      type="error"
      class="mb-4"
      style="white-space: pre-line"
    >
      {{ error }}
    </v-alert>

    <v-alert
      v-if="success"
      type="success"
      class="mb-4"
    >
      {{ success }}
    </v-alert>

    <v-progress-linear
      v-if="loading"
      indeterminate
      color="primary"
    />

    <template v-else-if="profileLoaded">
      <v-row>
        <v-col cols="12" md="6">
          <v-card class="pa-4">
            <v-card-title>
              Данные пользователя
            </v-card-title>

            <v-card-text>
              <v-form @submit.prevent="updateProfile">
                <v-text-field
                  v-model="username"
                  label="Имя пользователя"
                  variant="outlined"
                  readonly
                />

                <v-text-field
                  v-model="email"
                  label="Электронная почта"
                  type="email"
                  variant="outlined"
                  required
                />

                <v-btn
                  type="submit"
                  color="primary"
                  :loading="saving"
                  :disabled="changingPassword"
                  block
                >
                  Сохранить
                </v-btn>
              </v-form>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" md="6">
          <v-card class="pa-4">
            <v-card-title>
              Изменение пароля
            </v-card-title>

            <v-card-text>
              <v-form @submit.prevent="changePassword">
                <v-text-field
                  v-model="currentPassword"
                  label="Текущий пароль"
                  type="password"
                  variant="outlined"
                  required
                />

                <v-text-field
                  v-model="newPassword"
                  label="Новый пароль"
                  type="password"
                  variant="outlined"
                  required
                />

                <v-text-field
                  v-model="repeatPassword"
                  label="Повтор нового пароля"
                  type="password"
                  variant="outlined"
                  required
                />

                <v-btn
                  type="submit"
                  color="primary"
                  :loading="changingPassword"
                  :disabled="saving"
                  block
                >
                  Изменить пароль
                </v-btn>
              </v-form>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </template>
  </v-container>
</template>
