<template>
  <v-container class="py-6" style="max-width: 1100px">
    <PageHeader title="Профиль" subtitle="Изменение учётных данных пользователя" />

    <v-row>
      <!-- Личные данные: PATCH /auth/users/me/ -->
      <v-col cols="12" md="6">
        <v-card>
          <v-card-title>Личные данные</v-card-title>
          <v-card-subtitle>Зарегистрирован {{ formatDate(auth.user?.date_joined) }}</v-card-subtitle>
          <v-card-text>
            <v-form ref="profileRef" @submit.prevent="saveProfile">
              <v-text-field :model-value="auth.user?.username" label="Имя пользователя" disabled />
              <v-text-field v-model="profile.first_name" label="Имя" :error-messages="profileErrors.first_name" />
              <v-text-field v-model="profile.last_name" label="Фамилия" :error-messages="profileErrors.last_name" />
              <v-text-field v-model="profile.email" label="Email" type="email" :error-messages="profileErrors.email" />
              <v-btn type="submit" color="primary" :loading="profileLoading">Сохранить</v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" md="6">
        <!-- Смена логина: POST /auth/users/set_username/ -->
        <v-card class="mb-6">
          <v-card-title>Имя пользователя</v-card-title>
          <v-card-text>
            <v-form ref="usernameRef" @submit.prevent="saveUsername">
              <v-text-field
                v-model="usernameForm.new_username"
                label="Новое имя пользователя"
                :rules="[required]"
                :error-messages="usernameErrors.new_username"
              />
              <v-text-field
                v-model="usernameForm.current_password"
                label="Текущий пароль"
                type="password"
                autocomplete="current-password"
                :rules="[required]"
                :error-messages="usernameErrors.current_password"
              />
              <v-btn type="submit" color="primary" :loading="usernameLoading">Изменить</v-btn>
            </v-form>
          </v-card-text>
        </v-card>

        <!-- Смена пароля: POST /auth/users/set_password/ -->
        <v-card>
          <v-card-title>Пароль</v-card-title>
          <v-card-text>
            <v-form ref="passwordRef" @submit.prevent="savePassword">
              <v-text-field
                v-model="passwordForm.current_password"
                label="Текущий пароль"
                type="password"
                autocomplete="current-password"
                :rules="[required]"
                :error-messages="passwordErrors.current_password"
              />
              <v-text-field
                v-model="passwordForm.new_password"
                label="Новый пароль"
                type="password"
                autocomplete="new-password"
                :rules="[required]"
                :error-messages="passwordErrors.new_password"
              />
              <v-text-field
                v-model="passwordForm.new_password2"
                label="Повторите новый пароль"
                type="password"
                autocomplete="new-password"
                :rules="[required, (v) => v === passwordForm.new_password || 'Пароли не совпадают']"
              />
              <v-btn type="submit" color="primary" :loading="passwordLoading">Сменить пароль</v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import { reactive, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import { useAuthStore } from '@/stores/auth'
import { useNotifyStore } from '@/stores/notify'
import { required } from '@/composables/useForm'
import { fieldErrors } from '@/api/errors'
import { formatDate } from '@/utils/format'

const auth = useAuthStore()
const notify = useNotifyStore()

// --- личные данные ---
const profileRef = ref(null)
const profile = reactive({
  first_name: auth.user?.first_name || '',
  last_name: auth.user?.last_name || '',
  email: auth.user?.email || '',
})
const profileErrors = ref({})
const profileLoading = ref(false)

async function saveProfile() {
  profileLoading.value = true
  profileErrors.value = {}
  try {
    await auth.updateProfile(profile)
    notify.success('Данные сохранены')
  } catch (e) {
    profileErrors.value = fieldErrors(e)
    notify.error(e)
  } finally {
    profileLoading.value = false
  }
}

// --- смена имени пользователя ---
const usernameRef = ref(null)
const usernameForm = reactive({ new_username: '', current_password: '' })
const usernameErrors = ref({})
const usernameLoading = ref(false)

async function saveUsername() {
  const { valid } = await usernameRef.value.validate()
  if (!valid) return
  usernameLoading.value = true
  usernameErrors.value = {}
  try {
    await auth.setUsername(usernameForm)
    notify.success('Имя пользователя изменено')
    usernameRef.value.reset()
  } catch (e) {
    usernameErrors.value = fieldErrors(e)
    notify.error(e)
  } finally {
    usernameLoading.value = false
  }
}

// --- смена пароля ---
const passwordRef = ref(null)
const passwordForm = reactive({ current_password: '', new_password: '', new_password2: '' })
const passwordErrors = ref({})
const passwordLoading = ref(false)

async function savePassword() {
  const { valid } = await passwordRef.value.validate()
  if (!valid) return
  passwordLoading.value = true
  passwordErrors.value = {}
  try {
    await auth.setPassword(passwordForm)
    notify.success('Пароль изменён')
    passwordRef.value.reset()
  } catch (e) {
    passwordErrors.value = fieldErrors(e)
    notify.error(e)
  } finally {
    passwordLoading.value = false
  }
}
</script>
