<template>
  <v-row justify="center">
    <v-col cols="12" md="5">
      <v-card>
        <v-card-title>Регистрация</v-card-title>
        <v-card-text>
          <v-text-field v-model="form.username" label="Логин" />
          <v-text-field v-model="form.password" label="Пароль" type="password" />
          <v-alert v-if="error" type="error" density="compact">{{ error }}</v-alert>
          <v-btn color="success" block class="mt-2" @click="register">Создать аккаунт</v-btn>
          <p class="text-body-2 mt-3">
            Уже есть аккаунт? <router-link to="/login">Войти</router-link>
          </p>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<script>
import api from '../api'

export default {
  data() {
    return { form: { username: '', password: '' }, error: '' }
  },
  methods: {
    async register() {
      this.error = ''
      try {
        await api.post('users/', this.form)
        this.$router.push({ name: 'login' })
      } catch (e) {
        this.error = 'Проверьте логин и пароль (минимум 8 символов, не слишком простой)'
      }
    },
  },
}
</script>
