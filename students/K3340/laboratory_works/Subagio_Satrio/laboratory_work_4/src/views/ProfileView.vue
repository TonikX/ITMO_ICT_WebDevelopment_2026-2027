<template>
  <div>
    <h1 class="text-h5 mb-4">Личный кабинет</h1>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>
    <v-alert v-if="message" type="success" variant="tonal" class="mb-4">{{ message }}</v-alert>

    <v-row>
      <v-col cols="12" md="7">
        <v-card class="pa-4">
          <v-card-title>Личные данные</v-card-title>
          <v-card-subtitle>
            Логин: {{ auth.user?.username || '—' }}, роль: {{ roleLabel }}
          </v-card-subtitle>
          <v-card-text>
            <v-form @submit.prevent="saveProfile">
              <v-text-field v-model="profile.last_name" label="Фамилия" />
              <v-text-field v-model="profile.first_name" label="Имя" />
              <v-text-field v-model="profile.email" label="E-mail" type="email" />
              <v-text-field v-model="profile.phone" label="Телефон" />
              <v-btn type="submit" color="primary" :loading="saving">Сохранить</v-btn>
              <v-btn class="ml-2" variant="text" color="error" @click="signOut">Выйти</v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" md="5">
        <v-card class="pa-4">
          <v-card-title>Смена пароля</v-card-title>
          <v-card-text>
            <v-form @submit.prevent="changePassword">
              <v-text-field
                v-model="password.current_password"
                label="Текущий пароль"
                type="password"
                required
              />
              <v-text-field
                v-model="password.new_password"
                label="Новый пароль"
                type="password"
                required
              />
              <v-btn type="submit" color="primary" :loading="changing" block>
                Изменить пароль
              </v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </div>
</template>

<script>
import api from '@/api'
import { auth, fetchMe, logout } from '@/auth'
import { errorText } from '@/format'

const ROLE_LABELS = {
  admin: 'администратор',
  manager: 'менеджер',
  executor: 'исполнитель',
  client: 'клиент',
}

export default {
  name: 'ProfileView',
  data() {
    return {
      profile: { last_name: '', first_name: '', email: '', phone: '' },
      password: { current_password: '', new_password: '' },
      saving: false,
      changing: false,
      error: '',
      message: '',
    }
  },
  computed: {
    auth() {
      return auth
    },
    roleLabel() {
      return ROLE_LABELS[auth.user?.role] || auth.user?.role || '—'
    },
  },
  async mounted() {
    const user = auth.user || (await fetchMe())
    if (user) {
      this.profile = {
        last_name: user.last_name || '',
        first_name: user.first_name || '',
        email: user.email || '',
        phone: user.phone || '',
      }
    }
  },
  methods: {
    async saveProfile() {
      this.saving = true
      this.error = ''
      this.message = ''
      try {
        const { data } = await api.patch('/auth/users/me/', this.profile)
        auth.user = data
        this.message = 'Данные сохранены.'
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.saving = false
      }
    },
    async changePassword() {
      this.changing = true
      this.error = ''
      this.message = ''
      try {
        await api.post('/auth/users/set_password/', this.password)
        this.password = { current_password: '', new_password: '' }
        this.message = 'Пароль изменён.'
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.changing = false
      }
    },
    async signOut() {
      await logout()
      this.$router.push('/')
    },
  },
}
</script>
