<template>
  <v-card class="mx-auto pa-6" max-width="600">
    <h1 class="mb-4">Личный кабинет</h1>

    <p class="mb-4">Логин: {{ user.username }}</p>

    <v-alert v-if="message" type="success" class="mb-4">
      {{ message }}
    </v-alert>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <h2 class="mb-4">Контактные данные</h2>

    <v-text-field
      v-model="user.email"
      label="Email"
      type="email"
    />

    <v-btn color="primary" @click="saveProfile">
      Сохранить
    </v-btn>

    <v-divider class="my-6" />

    <h2 class="mb-4">Смена пароля</h2>

    <v-text-field
      v-model="currentPassword"
      label="Текущий пароль"
      type="password"
    />

    <v-text-field
      v-model="newPassword"
      label="Новый пароль"
      type="password"
    />

    <v-btn color="primary" @click="changePassword">
      Изменить пароль
    </v-btn>

    <v-divider class="my-6" />

    <v-btn color="error" @click="logout">
      Выйти
    </v-btn>
  </v-card>
</template>

<script>
import api from '@/api'

export default {
  data() {
    return {
      user: {},
      currentPassword: '',
      newPassword: '',
      message: '',
      error: ''
    }
  },

  methods: {
    async loadProfile() {
      try {
        const response = await api.get('auth/users/me/')
        this.user = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить профиль'
      }
    },

    async saveProfile() {
      this.error = ''
      this.message = ''

      try {
        await api.patch('auth/users/me/', {
          email: this.user.email
        })

        this.message = 'Данные успешно сохранены'
      } catch (error) {
        this.error = 'Не удалось сохранить данные'
      }
    },

    async changePassword() {
      this.error = ''
      this.message = ''

      try {
        await api.post('auth/users/set_password/', {
          current_password: this.currentPassword,
          new_password: this.newPassword
        })

        this.currentPassword = ''
        this.newPassword = ''
        this.message = 'Пароль успешно изменён'
      } catch (error) {
        this.error = 'Не удалось изменить пароль'
      }
    },

    async logout() {
      try {
        await api.post('auth/token/logout/')
        sessionStorage.removeItem('token')
        this.$router.push('/login')
      } catch (error) {
        this.error = 'Не удалось выйти'
      }
    }
  },

  mounted() {
    this.loadProfile()
  }
}
</script>