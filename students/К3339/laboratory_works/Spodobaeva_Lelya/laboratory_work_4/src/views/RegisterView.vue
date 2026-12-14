<script>
import { api, apiError } from '../api.js'
import { required, usernameRule, emailRule, passwordRule } from '../validation.js'

export default {
  data() {
    return {
      username: '', email: '', password: '', confirmation: '', error: '', loading: false,
      required, usernameRule, emailRule, passwordRule,
    }
  },
  methods: {
    confirmPassword(value) {
      return value === this.password || 'Пароли не совпадают.'
    },
    async register() {
      if (this.loading) return
      this.error = ''
      this.loading = true
      try {
        if (!(await this.$refs.form.validate()).valid) return
        await api.post('/auth/users/', {
          username: this.username.trim(),
          email: this.email.trim(),
          password: this.password,
        })
        await this.$router.replace({ name: 'login', query: { registered: '1' } })
      } catch (error) {
        this.error = apiError(error)
      } finally {
        this.loading = false
      }
    },
  },
}
</script>

<template>
  <section class="auth-content">
    <router-link :to="{ name: 'home' }" class="auth-brand">
      <span class="brand-icon"><v-icon icon="mdi-bookshelf" size="21" aria-hidden="true" /></span>
      Библиотека
    </router-link>
    <v-card class="panel auth-card" rounded="lg">
      <v-card-text>
        <h1 class="page-title mb-5">Регистрация</h1>
        <v-alert v-if="error" role="alert" class="mb-4" type="error" variant="tonal" :icon="false">
          {{ error }}
        </v-alert>
        <v-form ref="form" novalidate @submit.prevent="register">
          <v-text-field
            v-model="username" label="Логин" autocomplete="username" :rules="[required, usernameRule]"
            variant="outlined" density="comfortable" required
          />
          <v-text-field
            v-model="email" label="Электронная почта" type="email" autocomplete="email" :rules="[required, emailRule]"
            variant="outlined" density="comfortable" required
          />
          <v-text-field
            v-model="password" label="Пароль" type="password" autocomplete="new-password" :rules="[required, passwordRule]"
            variant="outlined" density="comfortable" required
          />
          <v-text-field
            v-model="confirmation" label="Подтверждение пароля" type="password"
            autocomplete="new-password" :rules="[required, confirmPassword]"
            variant="outlined" density="comfortable" required
          />
          <v-btn class="action mt-1" color="primary" variant="flat" block type="submit" :loading="loading">
            Создать аккаунт
          </v-btn>
        </v-form>
        <router-link :to="{ name: 'login' }" class="d-inline-block auth-link mt-5">Вернуться ко входу</router-link>
      </v-card-text>
    </v-card>
  </section>
</template>
