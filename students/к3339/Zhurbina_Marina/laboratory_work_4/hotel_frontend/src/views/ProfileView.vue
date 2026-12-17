<template>
  <v-container max-width="520">
    <v-card title="Профиль">
      <v-card-text>
        <v-text-field v-model="username" label="Логин" />
        <v-text-field v-model="email" label="Email" />
        <v-btn color="primary" :disabled="saving" @click="saveProfile">Сохранить данные</v-btn>

        <v-divider class="my-4" />

        <v-text-field v-model="currentPassword" label="Текущий пароль" type="password" />
        <v-text-field v-model="newPassword" label="Новый пароль" type="password" />
        <v-btn color="primary" :disabled="saving" @click="changePassword">Сменить пароль</v-btn>

        <v-alert v-if="message" type="success" :text="message" class="mt-4" />
        <v-alert v-if="error" type="error" :text="error" class="mt-4" />
      </v-card-text>
    </v-card>

    <v-btn color="error" block class="mt-4" @click="logout">Выйти</v-btn>
  </v-container>
</template>

<script>
import http from '@/api/http'
import { clearToken } from '@/auth'
import { errorText } from '@/api/errors'

export default {
  name: 'ProfileView',
  data() {
    return {
      username: '',
      email: '',
      currentPassword: '',
      newPassword: '',
      message: '',
      error: '',
      saving: false
    }
  },
  methods: {
    async fetchProfile() {
      try {
        const response = await http.get('/auth/users/me/')
        this.username = response.data.username
        this.email = response.data.email
      } catch (e) {
        this.error = errorText(e)
      }
    },
    async saveProfile() {
      if (this.saving) return
      this.saving = true
      this.message = ''
      this.error = ''
      try {
        await http.patch('/auth/users/me/', {
          username: this.username,
          email: this.email
        })
        this.message = 'Данные сохранены'
      } catch (e) {
        this.error = errorText(e)
      } finally {
        this.saving = false
      }
    },
    async changePassword() {
      if (this.saving) return
      this.saving = true
      this.message = ''
      this.error = ''
      try {
        await http.post('/auth/users/set_password/', {
          current_password: this.currentPassword,
          new_password: this.newPassword
        })
        this.currentPassword = ''
        this.newPassword = ''
        this.message = 'Пароль изменён'
      } catch (e) {
        this.error = errorText(e)
      } finally {
        this.saving = false
      }
    },
    async logout() {
      try {
        await http.post('/auth/token/logout/')
      } catch (e) {
        this.error = errorText(e)
      }
      clearToken()
      this.$router.push({ name: 'login' })
    }
  },
  mounted() {
    this.fetchProfile()
  }
}
</script>
