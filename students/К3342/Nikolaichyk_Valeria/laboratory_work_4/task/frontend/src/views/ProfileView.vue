<template>
  <v-container class="mt-8" style="max-width: 800px">

    <h1 class="mb-5">
      <v-icon color="primary">mdi-account-circle</v-icon>
      Личный кабинет
    </h1>

    <v-alert v-if="success" type="success" class="mb-4">
      {{ success }}
    </v-alert>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="pa-6 mb-5" elevation="3">
      <h2 class="mb-4">Учётные данные</h2>

      <v-form @submit.prevent="updateProfile">

        <v-text-field
            v-model="user.username"
            label="Имя пользователя"
            variant="outlined"
            prepend-inner-icon="mdi-account"
            readonly
        />

        <v-text-field
            v-model="user.email"
            label="Электронная почта"
            variant="outlined"
            prepend-inner-icon="mdi-email"
            type="email"
            required
        />

        <v-btn color="primary" type="submit">
          Сохранить изменения
        </v-btn>

      </v-form>
    </v-card>

    <v-card class="pa-6 mb-5" elevation="3">
      <h2 class="mb-4">Изменение имени пользователя</h2>

      <v-form @submit.prevent="changeUsername">

        <v-text-field
            v-model="newUsername"
            label="Новое имя пользователя"
            variant="outlined"
            required
        />

        <v-text-field
            v-model="usernamePassword"
            label="Текущий пароль"
            type="password"
            variant="outlined"
            required
        />

        <v-btn color="primary" type="submit">
          Изменить имя
        </v-btn>

      </v-form>
    </v-card>

    <v-card class="pa-6 mb-5" elevation="3">
      <h2 class="mb-4">Изменение пароля</h2>

      <v-form @submit.prevent="changePassword">

        <v-text-field
            v-model="currentPassword"
            label="Текущий пароль"
            type="password"
            variant="outlined"
            required
        />

        <v-text-field
            v-model="newPassword"
            label="Новый пароль"
            type="password"
            variant="outlined"
            required
        />

        <v-text-field
            v-model="confirmPassword"
            label="Повторите новый пароль"
            type="password"
            variant="outlined"
            required
        />

        <v-btn color="primary" type="submit">
          Изменить пароль
        </v-btn>

      </v-form>
    </v-card>

    <v-btn variant="outlined" color="primary" to="/home">
      <v-icon start>mdi-arrow-left</v-icon>
      На главную
    </v-btn>

  </v-container>
</template>

<script>
import api from '../api'

export default {
  data() {
    return {
      user: {
        username: '',
        email: ''
      },

      newUsername: '',
      usernamePassword: '',
      currentPassword: '',
      newPassword: '',
      confirmPassword: '',
      success: '',
      error: ''
    }
  },

  methods: {
    clearMessages() {
      this.success = ''
      this.error = ''
    },

    showError(e) {
      this.error = e.response?.data
          ? Object.values(e.response.data).flat().join(' ')
          : 'Ошибка соединения с сервером'
    },

    async fetchProfile() {
      try {
        const response = await api.get('/auth/users/me/')
        this.user = response.data
      } catch (e) {
        this.showError(e)
      }
    },

    async updateProfile() {
      this.clearMessages()

      try {
        const response = await api.patch('/auth/users/me/', {
          email: this.user.email
        })

        this.user = response.data
        this.success = 'Учётные данные успешно обновлены'
      } catch (e) {
        this.showError(e)
      }
    },

    async changeUsername() {
      this.clearMessages()

      try {
        await api.post('/auth/users/set_username/', {
          new_username: this.newUsername,
          current_password: this.usernamePassword
        })

        this.newUsername = ''
        this.usernamePassword = ''
        await this.fetchProfile()
        this.success = 'Имя пользователя успешно изменено'
      } catch (e) {
        this.showError(e)
      }
    },

    async changePassword() {
      this.clearMessages()

      if (this.newPassword !== this.confirmPassword) {
        this.error = 'Пароли не совпадают'
        return
      }

      try {
        await api.post('/auth/users/set_password/', {
          current_password: this.currentPassword,
          new_password: this.newPassword
        })

        localStorage.removeItem('token')
        alert('Пароль изменён. Войдите в систему заново.')
        this.$router.push('/login')

      } catch (e) {
        this.showError(e)
      }
    }
  },

  mounted() {
    this.fetchProfile()
  }
}
</script>