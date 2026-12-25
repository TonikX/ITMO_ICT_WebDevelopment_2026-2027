<template>
  <div style="max-width: 760px; margin: 0 auto;">
    <div class="kasumori-brand-sub mb-1">KASUMORI • FOREST RESIDENCE</div>
    <h1 class="kasumori-page-title">Учётные данные администратора</h1>
    <hr class="kasumori-divider" />

    <v-card class="kasumori-card pa-6 mb-5">
      <div class="kasumori-section-title mb-4">&gt; Профиль и контакты</div>

      <v-alert
        v-if="profileMessage"
        :class="profileMessageType === 'error' ? 'kasumori-alert-error mb-4' : 'mb-4'"
        :color="profileMessageType === 'success' ? 'success' : undefined"
        :variant="profileMessageType === 'success' ? 'tonal' : 'flat'"
      >
        {{ profileMessage }}
      </v-alert>

      <v-form @submit.prevent="updateEmail">
        <v-row>
          <v-col cols="12" sm="6">
            <label class="kasumori-label">Текущий логин</label>
            <v-text-field
              v-model="currentUsername"
              variant="outlined"
              density="compact"
              single-line
              hide-details="auto"
              readonly
              class="kasumori-input"
            />
          </v-col>
          <v-col cols="12" sm="6">
            <label class="kasumori-label">Email</label>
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
          </v-col>
        </v-row>
        <div class="mt-4">
          <v-btn type="submit" height="46" px="6" class="kasumori-btn" :loading="savingProfile">
            Сохранить email
          </v-btn>
        </div>
      </v-form>
    </v-card>

    <v-card class="kasumori-card pa-6 mb-5">
      <div class="kasumori-section-title mb-4">&gt; Изменение логина</div>

      <v-alert
        v-if="usernameMessage"
        :class="usernameMessageType === 'error' ? 'kasumori-alert-error mb-4' : 'mb-4'"
        :color="usernameMessageType === 'success' ? 'success' : undefined"
        :variant="usernameMessageType === 'success' ? 'tonal' : 'flat'"
      >
        {{ usernameMessage }}
      </v-alert>

      <v-form @submit.prevent="changeUsername">
        <v-row>
          <v-col cols="12" sm="6">
            <label class="kasumori-label">Новый логин</label>
            <v-text-field
              v-model="newUsername"
              placeholder="Введите новый логин"
              variant="outlined"
              density="compact"
              single-line
              hide-details="auto"
              class="kasumori-input"
              required
            />
          </v-col>
          <v-col cols="12" sm="6">
            <label class="kasumori-label">Текущий пароль</label>
            <v-text-field
              v-model="usernamePassword"
              type="password"
              placeholder="Подтвердите паролем"
              variant="outlined"
              density="compact"
              single-line
              hide-details="auto"
              class="kasumori-input"
              required
            />
          </v-col>
        </v-row>
        <div class="mt-4">
          <v-btn
            type="submit"
            height="46"
            class="kasumori-btn"
            :loading="savingUsername"
            :disabled="!newUsername || !usernamePassword"
          >
            Обновить логин
          </v-btn>
        </div>
      </v-form>
    </v-card>

    <v-card class="kasumori-card pa-6">
      <div class="kasumori-section-title mb-4">&gt; Безопасность и пароль</div>

      <v-alert
        v-if="passwordMessage"
        :class="passwordMessageType === 'error' ? 'kasumori-alert-error mb-4' : 'mb-4'"
        :color="passwordMessageType === 'success' ? 'success' : undefined"
        :variant="passwordMessageType === 'success' ? 'tonal' : 'flat'"
      >
        {{ passwordMessage }}
      </v-alert>

      <v-form @submit.prevent="changePassword">
        <v-row>
          <v-col cols="12" sm="6">
            <label class="kasumori-label">Текущий пароль</label>
            <v-text-field
              v-model="currentPassword"
              type="password"
              placeholder="Текущий пароль"
              variant="outlined"
              density="compact"
              single-line
              hide-details="auto"
              class="kasumori-input"
              required
            />
          </v-col>
          <v-col cols="12" sm="6">
            <label class="kasumori-label">Новый пароль</label>
            <v-text-field
              v-model="newPassword"
              type="password"
              placeholder="Новый пароль"
              variant="outlined"
              density="compact"
              single-line
              hide-details="auto"
              class="kasumori-input"
              required
            />
          </v-col>
        </v-row>
        <div class="mt-4">
          <v-btn
            type="submit"
            height="46"
            class="kasumori-btn"
            :loading="savingPassword"
            :disabled="!currentPassword || !newPassword"
          >
            Изменить пароль
          </v-btn>
        </div>
      </v-form>
    </v-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { formatApiError } from '@/services/api'
import { fetchCurrentUser } from '@/services/auth'

const currentUsername = ref('')
const email = ref('')
const savingProfile = ref(false)
const profileMessage = ref('')
const profileMessageType = ref('success')

const newUsername = ref('')
const usernamePassword = ref('')
const savingUsername = ref(false)
const usernameMessage = ref('')
const usernameMessageType = ref('success')

const currentPassword = ref('')
const newPassword = ref('')
const savingPassword = ref(false)
const passwordMessage = ref('')
const passwordMessageType = ref('success')

onMounted(async () => {
  try {
    const user = await fetchCurrentUser()
    if (user) {
      currentUsername.value = user.username || ''
      email.value = user.email || ''
    }
  } catch (err) {
    profileMessageType.value = 'error'
    profileMessage.value = formatApiError(err)
  }
})

async function updateEmail() {
  profileMessage.value = ''
  savingProfile.value = true
  try {
    const res = await api.patch('/auth/users/me/', { email: email.value })
    email.value = res.data.email || ''
    profileMessageType.value = 'success'
    profileMessage.value = 'Email успешно обновлён'
  } catch (err) {
    profileMessageType.value = 'error'
    profileMessage.value = formatApiError(err)
  } finally {
    savingProfile.value = false
  }
}

async function changeUsername() {
  usernameMessage.value = ''
  savingUsername.value = true
  try {
    await api.post('/auth/users/set_username/', {
      new_username: newUsername.value,
      current_password: usernamePassword.value,
    })
    currentUsername.value = newUsername.value
    newUsername.value = ''
    usernamePassword.value = ''
    await fetchCurrentUser()
    usernameMessageType.value = 'success'
    usernameMessage.value = 'Логин успешно изменён'
  } catch (err) {
    usernameMessageType.value = 'error'
    usernameMessage.value = formatApiError(err)
  } finally {
    savingUsername.value = false
  }
}

async function changePassword() {
  passwordMessage.value = ''
  savingPassword.value = true
  try {
    await api.post('/auth/users/set_password/', {
      current_password: currentPassword.value,
      new_password: newPassword.value,
    })
    currentPassword.value = ''
    newPassword.value = ''
    passwordMessageType.value = 'success'
    passwordMessage.value = 'Пароль успешно изменён'
  } catch (err) {
    passwordMessageType.value = 'error'
    passwordMessage.value = formatApiError(err)
  } finally {
    savingPassword.value = false
  }
}
</script>