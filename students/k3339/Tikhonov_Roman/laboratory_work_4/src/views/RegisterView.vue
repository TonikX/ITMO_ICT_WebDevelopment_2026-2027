<template>
  <v-container max-width="420" class="mt-8">
    <h1 class="mb-4">Регистрация</h1>
    <v-form @submit.prevent="submit">
      <v-text-field v-model="form.username" label="Логин (латиница)" required />
      <v-text-field v-model="form.password" label="Пароль" type="password" required />
      <v-alert v-for="message in errors" :key="message" type="error" class="mb-4">{{ message }}</v-alert>
      <v-btn type="submit" color="primary" block :loading="saving">Создать учётную запись</v-btn>
    </v-form>
    <p class="mt-4">
      Уже есть учётная запись?
      <router-link to="/login">Войти</router-link>
    </p>
  </v-container>
</template>

<script>
import auth from '@/api/auth'
import { errorMessages } from '@/utils/errors'

export default {
  data() {
    return { form: { username: '', password: '' }, errors: [], saving: false }
  },
  methods: {
    async submit() {
      if (this.saving) return
      this.saving = true
      this.errors = []
      try {
        await auth.register({
          username: this.form.username,
          password: this.form.password
        })
        this.$router.push('/login')
      } catch (e) {
        this.errors = errorMessages(e)
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
