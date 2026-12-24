<script setup>
import { ref, onMounted } from 'vue'
import { user, clearUser, api, errorText, read, logout, message } from '../api.js'
import AscentList from '../components/AscentList.vue'

const email = ref(user.value.email)
const current = ref('')
const password = ref('')
const error = ref('')
const saving = ref(false)
const rows = ref(null)

onMounted(async () => {
  if (user.value.climber) {
    try {
      rows.value = await read('ascents/', { mine: 1 })
    } catch (e) {
      error.value = errorText(e)
    }
  }
})

async function save(changePassword) {
  saving.value = true
  error.value = ''
  try {
    if (changePassword) {
      await api.post('auth/users/set_password/', { current_password: current.value, new_password: password.value })
      clearUser()
      message.value = 'Пароль изменен. Войдите с новым паролем.'
    } else {
      const { data } = await api.patch('auth/users/me/', { email: email.value.trim() })
      user.value = data
      message.value = 'Почта обновлена'
    }
  } catch (e) {
    error.value = errorText(e)
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <div v-if="user" class="stack">
    <div class="toolbar">
      <div><p class="kicker">Личный кабинет</p><h1>{{ user.full_name || user.username }}</h1></div>
      <v-btn variant="outlined" @click="logout">Выйти</v-btn>
    </div>
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <div class="pair">
      <form class="panel stack" @submit.prevent="save(false)">
        <h2>Учетная запись</h2>
        <p>{{ user.username }}, {{ user.is_staff ? 'Администратор' : 'Пользователь' }}</p>
        <v-text-field v-model="email" type="email" autocomplete="email" name="email" spellcheck="false" label="Электронная почта" required/>
        <v-btn :loading="saving" type="submit" color="primary">Сохранить почту</v-btn>
      </form>
      <form class="panel stack" @submit.prevent="save(true)">
        <h2>Смена пароля</h2>
        <v-text-field v-model="current" type="password" label="Текущий пароль" autocomplete="current-password" name="current_password" required/>
        <v-text-field v-model="password" type="password" label="Новый пароль" autocomplete="new-password" name="new_password" required/>
        <v-btn :loading="saving" type="submit" color="primary">Изменить пароль</v-btn>
      </form>
    </div>
    <h2>Мои восхождения</h2>
    <p v-if="!user.climber" class="panel">Для просмотра своих выходов попросите администратора связать аккаунт с карточкой альпиниста.</p>
    <AscentList v-else-if="rows" :rows="rows" :own="user.climber"/>
  </div>
</template>
