<template>
  <v-row justify="center">
    <v-col cols="12" md="6" lg="5">
      <v-card class="pa-4">
        <v-card-title>Регистрация</v-card-title>
        <v-card-text>
          <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>
          <v-form @submit.prevent="submit">
            <v-text-field v-model="form.username" label="Логин" required />
            <v-text-field v-model="form.email" label="E-mail" type="email" required />
            <v-text-field v-model="form.password" label="Пароль" type="password" required />
            <v-text-field
              v-model="form.password2"
              label="Повторите пароль"
              type="password"
              required
            />
            <v-btn type="submit" color="primary" :loading="loading" block>Создать аккаунт</v-btn>
          </v-form>
          <div class="mt-4 text-center">
            Уже есть аккаунт?
            <router-link to="/login">Войти</router-link>
          </div>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<script>
import api from '@/api'
import { errorText } from '@/format'

export default {
  name: 'RegisterView',
  data() {
    return {
      form: { username: '', email: '', password: '', password2: '' },
      loading: false,
      error: '',
    }
  },
  methods: {
    async submit() {
      this.error = ''
      if (this.form.password !== this.form.password2) {
        this.error = 'Пароли не совпадают.'
        return
      }
      this.loading = true
      try {
        await api.post('/auth/users/', {
          username: this.form.username,
          email: this.form.email,
          password: this.form.password,
        })
        this.$router.push({ path: '/login', query: { registered: 1 } })
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.loading = false
      }
    },
  },
}
</script>
