<script setup>
import { ref, onMounted } from 'vue'
import api from '../services/api'

const user = ref(null)
const email = ref('')
const currentPassword = ref('')
const newPassword = ref('')
const confirmPassword = ref('')
const error = ref('')
const success = ref('')
const loading = ref(false)

function showError(e) {
  error.value = e.response?.data
    ? Object.values(e.response.data).flat().join(' ')
    : 'Ошибка соединения с сервером'
}

onMounted(async () => {
  try {
    const response = await api.get('/auth/users/me/')
    user.value = response.data
    email.value = response.data.email
  } catch (e) {
    showError(e)
  }
})

async function saveProfile() {
  error.value = ''
  success.value = ''
  loading.value = true

  try {
    const response = await api.patch('/auth/users/me/', {
      email: email.value,
    })
    user.value = response.data
    success.value = 'Данные успешно обновлены'
  } catch (e) {
    showError(e)
  } finally {
    loading.value = false
  }
}

async function changePassword() {
  error.value = ''
  success.value = ''

  if (!currentPassword.value || !newPassword.value) {
    error.value = 'Заполните все поля'
    return
  }

  if (newPassword.value !== confirmPassword.value) {
    error.value = 'Новые пароли не совпадают'
    return
  }

  loading.value = true

  try {
    await api.post('/auth/users/set_password/', {
      current_password: currentPassword.value,
      new_password: newPassword.value,
    })

    success.value = 'Пароль успешно изменён'
    currentPassword.value = ''
    newPassword.value = ''
    confirmPassword.value = ''
  } catch (e) {
    showError(e)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <v-container class="py-8">
    <h1 class="mb-6">Личный кабинет</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-alert v-if="success" type="success" class="mb-4">
      {{ success }}
    </v-alert>

    <v-row v-if="user">
      <v-col cols="12" md="6">
        <v-card class="pa-6">
          <v-card-title class="mb-4">
            Учётные данные
          </v-card-title>

          <v-form @submit.prevent="saveProfile">
            <v-text-field
              :model-value="user.username"
              label="Логин"
              variant="outlined"
              readonly
            />

            <v-text-field
              v-model="email"
              label="Email"
              type="email"
              variant="outlined"
            />

            <v-btn
              type="submit"
              color="indigo-darken-4"
              :loading="loading"
            >
              Сохранить изменения
            </v-btn>
          </v-form>
        </v-card>
      </v-col>

      <v-col cols="12" md="6">
        <v-card class="pa-6">
          <v-card-title class="mb-4">
            Смена пароля
          </v-card-title>

          <v-form @submit.prevent="changePassword">
            <v-text-field
              v-model="currentPassword"
              label="Текущий пароль"
              type="password"
              variant="outlined"
            />

            <v-text-field
              v-model="newPassword"
              label="Новый пароль"
              type="password"
              variant="outlined"
            />

            <v-text-field
              v-model="confirmPassword"
              label="Повторите новый пароль"
              type="password"
              variant="outlined"
            />

            <v-btn
              type="submit"
              color="indigo-darken-4"
              :loading="loading"
            >
              Изменить пароль
            </v-btn>
          </v-form>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>
