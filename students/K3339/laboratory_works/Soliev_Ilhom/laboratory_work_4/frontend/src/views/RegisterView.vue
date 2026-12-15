<template>
  <v-container class="fill-height" fluid>
    <v-row justify="center">
      <v-col cols="12" sm="8" md="5" lg="4">
        <v-card elevation="4">
          <v-card-item>
            <v-card-title class="text-h5">Регистрация</v-card-title>
            <v-card-subtitle>Создаётся учётная запись работника</v-card-subtitle>
          </v-card-item>
          <v-card-text>
            <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>
            <v-form ref="form" @submit.prevent="submit">
              <v-text-field
                v-model="form.username"
                label="Логин"
                :rules="[required]"
                autocomplete="username"
              />
              <v-text-field
                v-model="form.email"
                label="Email"
                type="email"
                :rules="[required, emailRule]"
                autocomplete="email"
              />
              <v-text-field
                v-model="form.password"
                label="Пароль"
                type="password"
                :rules="[required, (v) => v.length >= 8 || 'Минимум 8 символов']"
                autocomplete="new-password"
              />
              <v-text-field
                v-model="repeat"
                label="Повторите пароль"
                type="password"
                :rules="[(v) => v === form.password || 'Пароли не совпадают']"
                autocomplete="new-password"
              />
              <v-btn type="submit" color="primary" block size="large" :loading="loading">
                Зарегистрироваться
              </v-btn>
            </v-form>
          </v-card-text>
          <v-card-actions class="justify-center">
            Уже есть учётная запись?
            <v-btn :to="{ name: 'login' }" variant="text" color="primary">Войти</v-btn>
          </v-card-actions>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script>
import { errorText } from '@/api/http'
import { auth } from '@/stores/auth'
import { notify } from '@/stores/notify'

export default {
  name: 'RegisterView',
  data() {
    return {
      form: { username: '', email: '', password: '' },
      repeat: '',
      loading: false,
      error: '',
    }
  },
  methods: {
    required: (value) => Boolean(value) || 'Обязательное поле',
    emailRule: (value) => /.+@.+\..+/.test(value) || 'Некорректный email',
    async submit() {
      const { valid } = await this.$refs.form.validate()
      if (!valid) return
      this.loading = true
      this.error = ''
      try {
        await auth.register({ ...this.form, username: this.form.username.trim() })
        notify('Учётная запись создана, теперь войдите.')
        this.$router.push({ name: 'login', query: { username: this.form.username.trim() } })
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.loading = false
      }
    },
  },
}
</script>
