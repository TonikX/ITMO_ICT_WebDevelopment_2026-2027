
<template>
  <v-container>
    <v-col cols="12" sm="8" md="6" class="mx-auto">

      <h1 class="text-center mb-5">Личный кабинет</h1>

      <v-text-field
        label="Текущий логин"
        v-model="username"
        readonly
      />

      <h3>Изменение логина</h3>

      <v-text-field
        label="Новый логин"
        v-model="newUsername"
      />

      <v-btn color="primary" block @click="changeUsername">
        Изменить логин
      </v-btn>

      <p>{{ loginMessage }}</p>

      <v-divider class="my-5" />

      <h3>Изменение пароля</h3>

      <v-text-field
        label="Текущий пароль"
        v-model="oldPassword"
        type="password"
      />

      <v-text-field
        label="Новый пароль"
        v-model="newPassword"
        type="password"
      />

      <v-text-field
        label="Повторите новый пароль"
        v-model="confirmPassword"
        type="password"
      />

      <v-btn color="primary" block @click="changePassword">
        Изменить пароль
      </v-btn>

      <p>{{ passwordMessage }}</p>

      <v-divider class="my-5" />

      <v-btn color="error" block @click="logout">
        Выйти из аккаунта
      </v-btn>

    </v-col>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api/axios'
import { useRouter } from 'vue-router'

const router = useRouter()

const username = ref('')
const newUsername = ref('')

const oldPassword = ref('')
const newPassword = ref('')
const confirmPassword = ref('')

const loginMessage = ref('')
const passwordMessage = ref('')

// Получение логина
async function loadProfile() {
  try {
    const response = await api.get(
      'http://127.0.0.1:8000/api/v1/auth/users/me/'
    )

    username.value = response.data.username
  } catch {
    loginMessage.value = 'Не удалось загрузить профиль'
  }
}

// Изменение логина
async function changeUsername() {
  loginMessage.value = ''

  if (!newUsername.value) {
    loginMessage.value = 'Введите новый логин'
    return
  }

  try {
    await api.patch(
      'http://127.0.0.1:8000/api/v1/auth/users/me/',
      {
        username: newUsername.value
      }
    )

    username.value = newUsername.value
    newUsername.value = ''
    loginMessage.value = 'Логин успешно изменён'

  } catch {
    loginMessage.value = 'Ошибка изменения логина'
  }
}

// Изменение пароля
async function changePassword() {
  passwordMessage.value = ''

  if (!oldPassword.value || !newPassword.value || !confirmPassword.value) {
    passwordMessage.value = 'Заполните все поля'
    return
  }

  if (newPassword.value !== confirmPassword.value) {
    passwordMessage.value = 'Пароли не совпадают'
    return
  }

  try {
    await api.post(
      'http://127.0.0.1:8000/api/v1/auth/users/set_password/',
      {
        current_password: oldPassword.value,
        new_password: newPassword.value,
        re_new_password: confirmPassword.value
      }
    )

    oldPassword.value = ''
    newPassword.value = ''
    confirmPassword.value = ''

    passwordMessage.value = 'Пароль успешно изменён'

  } catch {
    passwordMessage.value = 'Ошибка изменения пароля'
  }
}

function logout() {
  localStorage.removeItem('token')
  router.push('/login')
}

onMounted(loadProfile)
</script>
