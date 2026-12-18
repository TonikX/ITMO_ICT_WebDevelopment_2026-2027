<template>
  <v-container class="py-8">
    <h1 class="text-h4 mb-4">Личный кабинет</h1>

    <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4">
      {{ errorMessage }}
    </v-alert>
    <v-alert v-if="successMessage" type="success" variant="tonal" class="mb-4">
      {{ successMessage }}
    </v-alert>
    <v-progress-linear v-if="loading" indeterminate color="primary" class="mb-4" />

    <v-card v-else max-width="700">
      <v-card-text>
        <v-form @submit.prevent="saveProfile">
          <v-text-field
            v-model="form.username"
            label="Имя пользователя"
            required
          />
          <v-text-field v-model="form.first_name" label="Имя" />
          <v-text-field v-model="form.last_name" label="Фамилия" />
          <v-text-field
            v-model="form.email"
            label="Email"
            type="email"
          />
          <v-text-field v-model="form.phone" label="Телефон" />
          <v-text-field
            :model-value="roleLabel"
            label="Роль"
            readonly
          />

          <v-btn
            type="submit"
            color="primary"
            :loading="saving"
            :disabled="saving"
          >
            Сохранить
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>
  </v-container>
</template>

<script>
import api from '@/api'

export default {
  name: 'ProfileView',
  data() {
    return {
      loading: true,
      saving: false,
      errorMessage: '',
      successMessage: '',
      form: {
        username: '',
        first_name: '',
        last_name: '',
        email: '',
        phone: '',
      },
      role: '',
    }
  },
  computed: {
    roleLabel() {
      const roles = {
        dispatcher: 'Диспетчер',
        administrator: 'Администратор',
        driver: 'Водитель',
      }
      return roles[this.role] || this.role || 'Не указана'
    },
  },
  methods: {
    async loadProfile() {
      this.loading = true
      this.errorMessage = ''
      try {
        const { data } = await api.get('/auth/users/me/')
        this.form = {
          username: data.username || '',
          first_name: data.first_name || '',
          last_name: data.last_name || '',
          email: data.email || '',
          phone: data.phone || '',
        }
        this.role = data.role || ''
      } catch (error) {
        this.errorMessage = this.formatError(error, 'Не удалось загрузить личные данные.')
      } finally {
        this.loading = false
      }
    },
    async saveProfile() {
      this.saving = true
      this.errorMessage = ''
      this.successMessage = ''
      try {
        const { data } = await api.patch('/auth/users/me/', this.form)
        this.form = {
          username: data.username || '',
          first_name: data.first_name || '',
          last_name: data.last_name || '',
          email: data.email || '',
          phone: data.phone || '',
        }
        this.role = data.role || this.role
        this.successMessage = 'Личные данные сохранены.'
      } catch (error) {
        this.errorMessage = this.formatError(error, 'Не удалось сохранить личные данные.')
      } finally {
        this.saving = false
      }
    },
    formatError(error, fallback) {
      const data = error.response?.data
      if (!data) return error.message || fallback
      if (typeof data === 'string') return data
      if (data.detail) return data.detail
      return Object.entries(data)
        .map(([field, messages]) => {
          const text = Array.isArray(messages) ? messages.join(', ') : messages
          return `${field}: ${text}`
        })
        .join('; ')
    },
  },
  mounted() {
    this.loadProfile()
  },
}
</script>
