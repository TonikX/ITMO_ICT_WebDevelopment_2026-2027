<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import ChangePasswordForm from '../components/ChangePasswordForm.vue'
import ChangeUsernameDialog from '../components/ChangeUsernameDialog.vue'
import { useAuthStore } from '../stores/auth.js'
import { useNotificationStore } from '../stores/notification.js'

const auth = useAuthStore()
const notification = useNotificationStore()
const router = useRouter()
const email = ref('')
const emailErrors = ref([])
const emailMessage = ref('')
const loadError = ref('')
const loading = ref(false)
const savingEmail = ref(false)
const loggingOut = ref(false)

async function loadAccount() {
  loading.value = true
  loadError.value = ''

  try {
    const user = await auth.loadCurrentUser()
    email.value = user.email
  } catch (error) {
    loadError.value = error.userMessage
  } finally {
    loading.value = false
  }
}

function showReloadError(message) {
  loadError.value = `Логин сохранён, но обновить данные кабинета не удалось. ${message}`
}

async function saveEmail() {
  if (savingEmail.value) {
    return
  }

  const requestToken = auth.token
  savingEmail.value = true
  emailErrors.value = []
  emailMessage.value = ''

  try {
    const response = await apiClient.patch('/auth/users/me/', { email: email.value.trim() })
    if (requestToken === auth.token) {
      auth.updateUser(response.data)
      email.value = response.data.email
      notification.showSuccess('Электронная почта сохранена.')
    }
  } catch (error) {
    const formError = readFormErrors(error, { email: 'Введите корректный адрес электронной почты.' })
    emailErrors.value = formError.fields.email
    emailMessage.value = formError.message
  } finally {
    savingEmail.value = false
  }
}

async function logout() {
  if (loggingOut.value) {
    return
  }

  loggingOut.value = true
  let confirmed = false

  try {
    await apiClient.post('/auth/token/logout/')
    confirmed = true
  } catch (error) {
    confirmed = error.response?.status === 401
  } finally {
    auth.clearSession()
    await router.replace('/login')
    loggingOut.value = false
  }

  if (confirmed) {
    notification.showSuccess('Вы вышли из системы.')
  } else {
    notification.showError('Вы вышли из приложения. Подтвердить аннулирование токена на сервере не удалось.')
  }
}

onMounted(loadAccount)
</script>

<template>
  <div class="account-grid">
    <v-card color="surface" class="pa-6">
      <h2 class="text-h6 mb-4">Учётные данные</h2>

      <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка профиля" />
      <v-alert v-else-if="loadError" type="error" variant="tonal" density="comfortable">
        {{ loadError }}
        <div class="mt-2">
          <v-btn variant="text" @click="loadAccount">Повторить</v-btn>
        </div>
      </v-alert>
      <template v-else-if="auth.user">
        <div class="d-flex justify-space-between align-center flex-wrap ga-2 mb-4">
          <div>
            <div class="text-muted text-body-2">Логин</div>
            <strong>{{ auth.user.username }}</strong>
          </div>
          <ChangeUsernameDialog @reload-needed="showReloadError" />
        </div>
        <v-form novalidate :disabled="savingEmail || loggingOut" @submit.prevent="saveEmail">
          <v-text-field
            v-model="email"
            name="email"
            label="Электронная почта"
            type="email"
            autocomplete="email"
            :error-messages="emailErrors"
          />
          <v-alert v-if="emailMessage" type="error" variant="tonal" density="comfortable" class="mb-4">
            {{ emailMessage }}
          </v-alert>
          <v-btn type="submit" color="primary" :loading="savingEmail" :disabled="savingEmail || loggingOut">
            Сохранить изменения
          </v-btn>
        </v-form>
      </template>
    </v-card>

    <v-card color="surface" class="pa-6">
      <h2 class="text-h6 mb-4">Изменение пароля</h2>
      <ChangePasswordForm />
    </v-card>

    <v-card color="surface" class="account-exit pa-6">
      <h2 class="text-h6 mb-4">Выход из системы</h2>
      <v-btn variant="outlined" color="primary" :loading="loggingOut" :disabled="loggingOut" @click="logout">
        Выйти из системы
      </v-btn>
    </v-card>
  </div>
</template>
