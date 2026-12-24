<template>
  <v-card class="panel pa-6">
    <h1>Личный кабинет</h1>
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <v-alert v-if="success" type="success">Пароль изменён</v-alert>
    <div v-if="user">
      <p>Логин: {{ user.username }}</p>
      <p>Электронная почта: {{ user.email || 'не указана' }}</p>
    </div>
    <v-divider class="my-5" />
    <h2>Смена пароля</h2>
    <form @submit.prevent="changePassword">
      <v-text-field v-model="current" type="password" label="Текущий пароль" required />
      <v-text-field v-model="password" type="password" label="Новый пароль" required />
      <v-btn color="primary" type="submit" :loading="saving">Изменить пароль</v-btn>
      <v-btn variant="text" @click="logout">Выйти</v-btn>
    </form>
  </v-card>
</template>

<script>
import api, { errorText } from '@/api'

export default {
  data() {
    return { user: null, current: '', password: '', error: '', saving: false, success: false }
  },
  async mounted() {
    try {
      this.user = (await api.get('auth/users/me/')).data
    } catch (e) {
      this.error = errorText(e)
    }
  },
  methods: {
    async changePassword() {
      if (this.saving) return
      this.saving = true
      this.error = ''
      this.success = false
      try {
        await api.post('auth/users/set_password/', {
          current_password: this.current,
          new_password: this.password
        })
        this.current = ''
        this.password = ''
        this.success = true
      } catch (e) {
        this.error = errorText(e)
      } finally {
        this.saving = false
      }
    },
    async logout() {
      try {
        await api.post('auth/token/logout/')
        localStorage.removeItem('token')
        this.$router.replace('/')
      } catch (e) {
        this.error = errorText(e)
      }
    }
  }
}
</script>
