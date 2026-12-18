<template>
  <v-container>
    <h1 class="mb-5">Личный кабинет</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-alert v-if="message" type="success" class="mb-4">
      {{ message }}
    </v-alert>

    <v-card v-if="user" class="pa-5 mb-5" max-width="650">
      <v-card-title>Личные данные</v-card-title>

      <v-card-text>
        <v-form @submit.prevent="saveProfile">
          <v-text-field
            :model-value="user.username"
            label="Логин"
            readonly
            variant="outlined"
          />

          <v-text-field
            v-model="email"
            label="Электронная почта"
            type="email"
            variant="outlined"
          />

          <v-btn
            type="submit"
            color="primary"
            :disabled="loading"
          >
            Сохранить изменения
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>

    <v-card v-if="user" class="pa-5 mb-5" max-width="650">
      <v-card-title>Изменение пароля</v-card-title>

      <v-card-text>
        <v-form @submit.prevent="changePassword">
          <v-text-field
            v-model="currentPassword"
            label="Текущий пароль"
            type="password"
            autocomplete="current-password"
            variant="outlined"
          />

          <v-text-field
            v-model="newPassword"
            label="Новый пароль"
            type="password"
            autocomplete="new-password"
            variant="outlined"
          />

          <v-text-field
            v-model="confirmPassword"
            label="Повторите новый пароль"
            type="password"
            autocomplete="new-password"
            variant="outlined"
          />

          <v-btn
            type="submit"
            color="primary"
            :disabled="loading"
          >
            Изменить пароль
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>

    <v-btn
      color="error"
      variant="outlined"
      :disabled="loading"
      @click="logout"
    >
      Выйти из системы
    </v-btn>
  </v-container>
</template>

<script>
import api, { clearToken } from '../services/api'

export default {
  data() {
    return {
      user: null,
      email: '',
      currentPassword: '',
      newPassword: '',
      confirmPassword: '',
      loading: false,
      error: '',
      message: '',
    }
  },

  mounted() {
    this.loadProfile()
  },

  methods: {
    async loadProfile() {
      try {
        const response = await api.get('/auth/users/me/')

        this.user = response.data
        this.email = response.data.email || ''
      } catch (error) {
        if (error.response?.status === 401) {
          clearToken()
          this.$router.replace('/login')
        } else {
          this.error = 'Не удалось загрузить данные пользователя'
        }
      }
    },

    async saveProfile() {
      this.error = ''
      this.message = ''
      this.loading = true

      try {
        const response = await api.patch('/auth/users/me/', {
          email: this.email.trim(),
        })

        this.user = response.data
        this.message = 'Данные успешно сохранены'
      } catch {
        this.error = 'Не удалось сохранить данные'
      } finally {
        this.loading = false
      }
    },

    async changePassword() {
      this.error = ''
      this.message = ''

      if (!this.currentPassword || !this.newPassword) {
        this.error = 'Заполните все поля'
        return
      }

      if (this.newPassword !== this.confirmPassword) {
        this.error = 'Новые пароли не совпадают'
        return
      }

      this.loading = true

      try {
        await api.post('/auth/users/set_password/', {
          current_password: this.currentPassword,
          new_password: this.newPassword,
        })

        this.currentPassword = ''
        this.newPassword = ''
        this.confirmPassword = ''

        this.message = 'Пароль успешно изменён'
      } catch (error) {
        const data = error.response?.data

        this.error = data && typeof data === 'object'
          ? Object.values(data).flat().join(' ')
          : 'Не удалось изменить пароль'
      } finally {
        this.loading = false
      }
    },

    async logout() {
      this.error = ''
      this.loading = true

      try {
        await api.post('/auth/token/logout/')
      } catch (error) {
        if (error.response?.status !== 401) {
          this.error = 'Не удалось выйти из системы'
          this.loading = false
          return
        }
      }

      clearToken()
      this.$router.replace('/login')
    },
  },
}
</script>