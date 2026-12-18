<template>
  <v-row justify="center">
    <v-col cols="12" md="6" lg="5">
      <v-card class="pa-4">
        <v-card-title>Авторизация</v-card-title>
        <v-card-text>
          <v-alert v-if="$route.query.registered" type="success" variant="tonal" class="mb-4">
            Учётная запись создана. Войдите с новыми данными.
          </v-alert>
          <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>
          <v-form @submit.prevent="submit">
            <v-text-field v-model="username" label="Логин" autocomplete="username" required />
            <v-text-field
              v-model="password"
              label="Пароль"
              type="password"
              autocomplete="current-password"
              required
            />
            <v-btn type="submit" color="primary" :loading="loading" block>Войти</v-btn>
          </v-form>
          <div class="mt-4 text-center">
            Нет учётной записи?
            <router-link to="/register">Зарегистрироваться</router-link>
          </div>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<script>
import { login } from '@/auth'
import { errorText } from '@/format'

export default {
  name: 'LoginView',
  data() {
    return { username: '', password: '', loading: false, error: '' }
  },
  methods: {
    async submit() {
      this.loading = true
      this.error = ''
      try {
        await login(this.username, this.password)
        this.$router.push(this.$route.query.redirect || '/')
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.loading = false
      }
    },
  },
}
</script>
