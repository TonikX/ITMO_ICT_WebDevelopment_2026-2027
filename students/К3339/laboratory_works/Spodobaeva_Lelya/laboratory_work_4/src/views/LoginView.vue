<script>
import { api, apiError, setToken } from '../api.js'
import { required } from '../validation.js'

export default {
  data() {
    return { username: '', password: '', required, loading: false, error: '' }
  },
  methods: {
    async login() {
      if (this.loading) return
      this.error = ''
      this.loading = true
      try {
        if (!(await this.$refs.form.validate()).valid) return
        const { data } = await api.post('/auth/token/login/', {
          username: this.username.trim(),
          password: this.password,
        })
        setToken(data.auth_token)
        await this.$router.replace({ name: 'home' })
      } catch (error) {
        this.error = [400, 401].includes(error.response?.status)
          ? 'Неверный логин или пароль.'
          : apiError(error)
      } finally {
        this.password = ''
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
        <h1 class="page-title mb-5">Вход</h1>
        <v-alert v-if="$route.query.registered === '1'" class="mb-4" type="success" variant="tonal" :icon="false">
          Аккаунт создан. Теперь можно войти.
        </v-alert>
        <v-alert v-if="error" role="alert" class="mb-4" type="error" variant="tonal" :icon="false">
          {{ error }}
        </v-alert>
        <v-form ref="form" novalidate @submit.prevent="login">
          <v-text-field
            v-model="username" label="Логин" autocomplete="username" :rules="[required]"
            variant="outlined" density="comfortable" required
          />
          <v-text-field
            v-model="password" label="Пароль" autocomplete="current-password" :rules="[required]"
            type="password" variant="outlined" density="comfortable" required
          />
          <v-btn class="action mt-1" color="primary" variant="flat" block type="submit" :loading="loading">
            Войти
          </v-btn>
        </v-form>
        <router-link :to="{ name: 'register' }" class="d-inline-block auth-link mt-5">Зарегистрироваться</router-link>
      </v-card-text>
    </v-card>
  </section>
</template>
