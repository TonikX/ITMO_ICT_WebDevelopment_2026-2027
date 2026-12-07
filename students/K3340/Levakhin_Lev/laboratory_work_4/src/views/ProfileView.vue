<script setup>
import { reactive, ref } from 'vue'
import { api } from '../api.js'
import { useLoad } from '../useLoad.js'
import LoadState from '../components/LoadState.vue'

const form = reactive({ email: '', username: '', usernamePassword: '', current: '', password: '', confirm: '' })
const operation = ref('')
const feedback = reactive({ section: '', message: '', error: false })
const { data: user, loading, error, reload } = useLoad(async () => {
  const account = await api('auth/users/me/')
  form.email = account.email
  form.username = account.username
  return account
})

async function submit(section) {
  Object.assign(feedback, { section, message: '', error: false })
  if (section === 'password' && form.password !== form.confirm) {
    Object.assign(feedback, { message: 'Пароли не совпадают.', error: true })
    return
  }
  operation.value = section
  try {
    if (section === 'email') {
      user.value = await api('auth/users/me/', { method: 'PATCH', body: { email: form.email.trim() } })
      form.email = user.value.email
    } else if (section === 'username') {
      const username = form.username.trim()
      await api('auth/users/set_username/', {
        method: 'POST', body: { new_username: username, current_password: form.usernamePassword },
      })
      user.value.username = username
      form.username = username
      form.usernamePassword = ''
    } else {
      await api('auth/users/set_password/', {
        method: 'POST', body: { current_password: form.current, new_password: form.password },
      })
      Object.assign(form, { current: '', password: '', confirm: '' })
    }
    feedback.message = 'Изменения сохранены.'
  } catch (failure) {
    Object.assign(feedback, { message: failure.message, error: true })
  } finally {
    operation.value = ''
  }
}
</script>

<template>
  <div class="page-heading"><div><h1>Профиль</h1><p>Учётные данные сотрудника</p></div></div>
  <LoadState :loading="loading" :error="error" @retry="reload" />
  <div v-if="user" class="profile-grid">
    <section v-for="[section, title] in [['email', 'Электронная почта'], ['username', 'Имя пользователя'], ['password', 'Пароль']]" :key="section" class="panel panel-padding">
      <h2 class="mb-4">{{ title }}</h2>
      <form @submit.prevent="submit(section)">
        <v-text-field v-if="section === 'email'" v-model="form.email" label="Электронная почта" type="email" autocomplete="email" />
        <template v-else-if="section === 'username'">
          <v-text-field v-model="form.username" label="Новое имя пользователя" required maxlength="150" autocomplete="username" />
          <v-text-field v-model="form.usernamePassword" label="Текущий пароль" required type="password" autocomplete="current-password" />
        </template>
        <template v-else>
          <v-text-field v-model="form.current" label="Текущий пароль" required type="password" autocomplete="current-password" />
          <v-text-field v-model="form.password" label="Новый пароль" required minlength="8" type="password" autocomplete="new-password" />
          <v-text-field v-model="form.confirm" label="Повторите новый пароль" required type="password" autocomplete="new-password" />
        </template>
        <v-alert v-if="feedback.section === section && feedback.message" :type="feedback.error ? 'error' : 'success'" variant="tonal" class="mb-4">
          {{ feedback.message }}
        </v-alert>
        <v-btn color="primary" type="submit" :loading="operation === section" :disabled="!!operation && operation !== section">Сохранить</v-btn>
      </form>
    </section>
  </div>
</template>
