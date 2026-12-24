<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api, { extractApiError } from '../api/client'
import { useAuth } from '../stores/auth'

const router = useRouter()
const { user, fetchMe, logout } = useAuth()

const email = ref('')
const profileLoading = ref(false)
const profileError = ref('')
const profileSuccess = ref('')

const newUsername = ref('')
const usernameCurrentPassword = ref('')
const usernameLoading = ref(false)
const usernameError = ref('')
const usernameSuccess = ref('')

const currentPassword = ref('')
const newPassword = ref('')
const passwordLoading = ref(false)
const passwordError = ref('')
const passwordSuccess = ref('')

async function loadProfile() {
  try {
    const data = await fetchMe()
    email.value = data?.email || ''
  } catch (err) {
    profileError.value = extractApiError(err, 'Не удалось загрузить профиль.')
  }
}

async function saveEmail() {
  profileError.value = ''
  profileSuccess.value = ''
  profileLoading.value = true
  try {
    const { data } = await api.patch('/auth/users/me/', { email: email.value.trim() })
    user.value = data
    email.value = data.email || ''
    profileSuccess.value = 'E-mail обновлён.'
  } catch (err) {
    profileError.value = extractApiError(err, 'Не удалось обновить e-mail.')
  } finally {
    profileLoading.value = false
  }
}

async function changeUsername() {
  usernameError.value = ''
  usernameSuccess.value = ''
  if (!newUsername.value.trim() || !usernameCurrentPassword.value) {
    usernameError.value = 'Укажите новый логин и текущий пароль.'
    return
  }
  usernameLoading.value = true
  try {
    await api.post('/auth/users/set_username/', {
      new_username: newUsername.value.trim(),
      current_password: usernameCurrentPassword.value,
    })
    await fetchMe()
    newUsername.value = ''
    usernameCurrentPassword.value = ''
    usernameSuccess.value = 'Логин успешно изменён.'
  } catch (err) {
    usernameError.value = extractApiError(err, 'Не удалось изменить логин.')
  } finally {
    usernameLoading.value = false
  }
}

async function changePassword() {
  passwordError.value = ''
  passwordSuccess.value = ''
  if (!currentPassword.value || !newPassword.value) {
    passwordError.value = 'Заполните текущий и новый пароли.'
    return
  }
  passwordLoading.value = true
  try {
    await api.post('/auth/users/set_password/', {
      current_password: currentPassword.value,
      new_password: newPassword.value,
    })
    currentPassword.value = ''
    newPassword.value = ''
    passwordSuccess.value = 'Пароль успешно изменён.'
  } catch (err) {
    passwordError.value = extractApiError(err, 'Не удалось изменить пароль.')
  } finally {
    passwordLoading.value = false
  }
}

async function handleLogout() {
  await logout()
  router.push({ name: 'login' })
}

onMounted(loadProfile)
</script>

<template>
  <div>
    <div class="d-flex align-center justify-space-between mb-4">
      <h1 class="text-h5 font-weight-bold">Профиль пользователя</h1>
      <v-btn color="error" variant="outlined" prepend-icon="mdi-logout" @click="handleLogout">
        Выйти из системы
      </v-btn>
    </div>

    <v-row>
      <v-col cols="12" md="6">
        <v-card class="pa-5 mb-4" elevation="1">
          <div class="text-subtitle-1 font-weight-bold mb-3">Учётные данные</div>
          <v-alert v-if="profileError" type="error" variant="tonal" density="compact" class="mb-3">
            {{ profileError }}
          </v-alert>
          <v-alert v-if="profileSuccess" type="success" variant="tonal" density="compact" class="mb-3">
            {{ profileSuccess }}
          </v-alert>

          <v-text-field
            :model-value="user?.username || ''"
            label="Текущий логин"
            variant="outlined"
            density="compact"
            readonly
            class="mb-2"
          />
          <v-form @submit.prevent="saveEmail">
            <v-text-field
              v-model="email"
              label="Электронная почта"
              type="email"
              variant="outlined"
              density="compact"
              class="mb-2"
            />
            <v-btn type="submit" color="primary" :loading="profileLoading">
              Сохранить e-mail
            </v-btn>
          </v-form>
        </v-card>

        <v-card class="pa-5" elevation="1">
          <div class="text-subtitle-1 font-weight-bold mb-3">Смена логина</div>
          <v-alert v-if="usernameError" type="error" variant="tonal" density="compact" class="mb-3">
            {{ usernameError }}
          </v-alert>
          <v-alert v-if="usernameSuccess" type="success" variant="tonal" density="compact" class="mb-3">
            {{ usernameSuccess }}
          </v-alert>
          <v-form @submit.prevent="changeUsername">
            <v-text-field
              v-model="newUsername"
              label="Новый логин"
              variant="outlined"
              density="compact"
              class="mb-2"
              required
            />
            <v-text-field
              v-model="usernameCurrentPassword"
              label="Текущий пароль"
              type="password"
              variant="outlined"
              density="compact"
              class="mb-2"
              required
            />
            <v-btn type="submit" color="secondary" :loading="usernameLoading">
              Изменить логин
            </v-btn>
          </v-form>
        </v-card>
      </v-col>

      <v-col cols="12" md="6">
        <v-card class="pa-5" elevation="1">
          <div class="text-subtitle-1 font-weight-bold mb-3">Смена пароля</div>
          <v-alert v-if="passwordError" type="error" variant="tonal" density="compact" class="mb-3">
            {{ passwordError }}
          </v-alert>
          <v-alert v-if="passwordSuccess" type="success" variant="tonal" density="compact" class="mb-3">
            {{ passwordSuccess }}
          </v-alert>
          <v-form @submit.prevent="changePassword">
            <v-text-field
              v-model="currentPassword"
              label="Текущий пароль"
              type="password"
              variant="outlined"
              density="compact"
              class="mb-2"
              required
            />
            <v-text-field
              v-model="newPassword"
              label="Новый пароль"
              type="password"
              variant="outlined"
              density="compact"
              hint="Минимум 8 символов"
              persistent-hint
              class="mb-3"
              required
            />
            <v-btn type="submit" color="primary" :loading="passwordLoading">
              Обновить пароль
            </v-btn>
          </v-form>
        </v-card>
      </v-col>
    </v-row>
  </div>
</template>