<template>
  <v-container class="fill-height" fluid>
    <v-row justify="center">
      <v-col cols="12" sm="8" md="5" lg="4">
        <v-card elevation="4">
          <v-card-item>
            <v-card-title class="text-h5">
              <v-icon icon="mdi-egg" color="primary" class="mr-2" />Птицефабрика
            </v-card-title>
            <v-card-subtitle>Вход в систему учёта</v-card-subtitle>
          </v-card-item>
          <v-card-text>
            <v-alert v-if="$route.query.expired" type="info" variant="tonal" class="mb-4">
              Сессия закончилась, войдите снова.
            </v-alert>
            <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>
            <v-form @submit.prevent="submit">
              <v-text-field
                v-model="username"
                label="Логин"
                prepend-inner-icon="mdi-account"
                autocomplete="username"
                autofocus
              />
              <v-text-field
                v-model="password"
                label="Пароль"
                prepend-inner-icon="mdi-lock"
                :type="showPassword ? 'text' : 'password'"
                :append-inner-icon="showPassword ? 'mdi-eye-off' : 'mdi-eye'"
                autocomplete="current-password"
                @click:append-inner="showPassword = !showPassword"
              />
              <v-btn
                type="submit"
                color="primary"
                block
                size="large"
                :loading="loading"
                :disabled="!username || !password"
              >
                Войти
              </v-btn>
            </v-form>
          </v-card-text>
          <v-card-actions class="justify-center">
            Нет учётной записи?
            <v-btn :to="{ name: 'register' }" variant="text" color="primary">Регистрация</v-btn>
          </v-card-actions>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script>
import { errorText } from '@/api/http'
import { auth } from '@/stores/auth'

export default {
  name: 'LoginView',
  data() {
    return {
      username: this.$route.query.username || '',
      password: '',
      showPassword: false,
      loading: false,
      error: '',
    }
  },
  methods: {
    async submit() {
      this.loading = true
      this.error = ''
      try {
        await auth.login(this.username.trim(), this.password)
        this.$router.push(this.$route.query.next || '/chickens')
      } catch (error) {
        this.error =
          error.response?.status === 400 ? 'Неверный логин или пароль.' : errorText(error)
      } finally {
        this.loading = false
      }
    },
  },
}
</script>
