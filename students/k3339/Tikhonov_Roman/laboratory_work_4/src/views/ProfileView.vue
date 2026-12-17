<template>
  <v-container max-width="560">
    <h1 class="mb-4">Профиль</h1>
    <v-card class="mb-6">
      <v-card-title>Учётная запись: {{ username }}</v-card-title>
      <v-card-text>
        <v-form @submit.prevent="saveProfile">
          <v-text-field v-model="profile.email" label="Электронная почта" />
          <v-alert v-for="message in profileErrors" :key="message" type="error" class="mb-4">{{ message }}</v-alert>
          <v-alert v-if="profileSaved" type="success" class="mb-4">Данные сохранены</v-alert>
          <v-btn type="submit" color="primary" :loading="savingProfile">Сохранить</v-btn>
        </v-form>
      </v-card-text>
    </v-card>
    <v-card>
      <v-card-title>Смена пароля</v-card-title>
      <v-card-text>
        <v-form @submit.prevent="changePassword">
          <v-text-field v-model="passwords.current" label="Текущий пароль" type="password" required />
          <v-text-field v-model="passwords.new1" label="Новый пароль" type="password" required />
          <v-text-field v-model="passwords.new2" label="Повторите новый пароль" type="password" required />
          <v-alert v-for="message in passwordErrors" :key="message" type="error" class="mb-4">{{ message }}</v-alert>
          <v-alert v-if="passwordSaved" type="success" class="mb-4">Пароль изменён</v-alert>
          <v-btn type="submit" color="primary" :loading="savingPassword">Сменить пароль</v-btn>
        </v-form>
      </v-card-text>
    </v-card>
  </v-container>
</template>

<script>
import auth from '@/api/auth'
import { errorMessages } from '@/utils/errors'

export default {
  data() {
    return {
      username: '',
      profile: { email: '' },
      profileErrors: [],
      profileSaved: false,
      savingProfile: false,
      passwords: { current: '', new1: '', new2: '' },
      passwordErrors: [],
      passwordSaved: false,
      savingPassword: false
    }
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      try {
        const response = await auth.me()
        this.username = response.data.username
        this.profile.email = response.data.email || ''
      } catch (e) {
        this.profileErrors = errorMessages(e)
      }
    },
    async saveProfile() {
      if (this.savingProfile) return
      this.savingProfile = true
      this.profileErrors = []
      this.profileSaved = false
      try {
        await auth.updateProfile({ email: this.profile.email })
        this.profileSaved = true
      } catch (e) {
        this.profileErrors = errorMessages(e)
      } finally {
        this.savingProfile = false
      }
    },
    async changePassword() {
      if (this.savingPassword) return
      this.savingPassword = true
      this.passwordErrors = []
      this.passwordSaved = false
      if (this.passwords.new1 !== this.passwords.new2) {
        this.passwordErrors = ['Новый пароль и его повтор не совпадают']
        this.savingPassword = false
        return
      }
      try {
        await auth.setPassword({
          current_password: this.passwords.current,
          new_password: this.passwords.new1
        })
        this.passwords = { current: '', new1: '', new2: '' }
        this.passwordSaved = true
      } catch (e) {
        this.passwordErrors = errorMessages(e)
      } finally {
        this.savingPassword = false
      }
    }
  }
}
</script>
