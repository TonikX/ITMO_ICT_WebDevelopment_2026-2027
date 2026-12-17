<template>
  <v-container max-width="420" class="mt-8">
    <h1 class="mb-4">Вход</h1>
    <v-form @submit.prevent="submit">
      <v-text-field v-model="form.username" label="Логин" required />
      <v-text-field v-model="form.password" label="Пароль" type="password" required />
      <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
      <v-btn type="submit" color="primary" block :loading="saving">Войти</v-btn>
    </v-form>
    <p class="mt-4">
      Нет учётной записи?
      <router-link to="/register">Зарегистрироваться</router-link>
    </p>
  </v-container>
</template>

<script>
import auth from '@/api/auth'

export default {
  data() {
    return { form: { username: '', password: '' }, error: '', saving: false }
  },
  methods: {
    async submit() {
      if (this.saving) return
      this.saving = true
      this.error = ''
      try {
        const response = await auth.login({
          username: this.form.username,
          password: this.form.password
        })
        localStorage.setItem('token', response.data.auth_token)
        this.$router.push('/vacancies')
      } catch (e) {
        this.error = e.response && e.response.data && e.response.data.non_field_errors
          ? e.response.data.non_field_errors[0]
          : 'Не удалось войти. Проверьте сервер и CORS.'
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
