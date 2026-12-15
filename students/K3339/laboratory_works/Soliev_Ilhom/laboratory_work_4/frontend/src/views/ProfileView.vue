<template>
  <v-container max-width="900">
    <v-card class="mb-6" v-if="user">
      <v-card-item prepend-icon="mdi-account-circle">
        <v-card-title>{{ user.username }}</v-card-title>
        <v-card-subtitle>{{ roleTitle }} · зарегистрирован {{ formatDate(user.created_at) }}</v-card-subtitle>
      </v-card-item>
      <v-card-text>
        Email: {{ user.email }}<br />
        ID учётной записи: {{ user.id }}
        <span class="text-medium-emphasis">(по нему директор привязывает учётную запись к работнику)</span>
      </v-card-text>
    </v-card>

    <v-row>
      <v-col cols="12" md="4">
        <v-card title="Сменить email">
          <v-card-text>
            <v-form @submit.prevent="changeEmail">
              <v-text-field v-model="email" label="Новый email" type="email" />
              <v-btn type="submit" color="primary" block :loading="saving === 'email'" :disabled="!email">
                Сохранить
              </v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>
      <v-col cols="12" md="4">
        <v-card title="Сменить логин">
          <v-card-text>
            <v-form @submit.prevent="changeUsername">
              <v-text-field v-model="usernameForm.new_username" label="Новый логин" />
              <v-text-field
                v-model="usernameForm.current_password"
                label="Текущий пароль"
                type="password"
                autocomplete="current-password"
              />
              <v-btn
                type="submit"
                color="primary"
                block
                :loading="saving === 'username'"
                :disabled="!usernameForm.new_username || !usernameForm.current_password"
              >
                Сохранить
              </v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>
      <v-col cols="12" md="4">
        <v-card title="Сменить пароль">
          <v-card-text>
            <v-form @submit.prevent="changePassword">
              <v-text-field
                v-model="passwordForm.current_password"
                label="Текущий пароль"
                type="password"
                autocomplete="current-password"
              />
              <v-text-field
                v-model="passwordForm.new_password"
                label="Новый пароль"
                type="password"
                autocomplete="new-password"
              />
              <v-btn
                type="submit"
                color="primary"
                block
                :loading="saving === 'password'"
                :disabled="!passwordForm.current_password || !passwordForm.new_password"
              >
                Сохранить
              </v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <v-alert v-if="error" type="error" variant="tonal" class="mt-6">{{ error }}</v-alert>

    <v-btn class="mt-6" color="error" variant="tonal" prepend-icon="mdi-logout" @click="logout">
      Выйти из системы
    </v-btn>
  </v-container>
</template>

<script>
import { errorText, http } from '@/api/http'
import { auth } from '@/stores/auth'
import { notify } from '@/stores/notify'
import { formatDate, ROLES } from '@/utils/format'

export default {
  name: 'ProfileView',
  data() {
    return {
      email: '',
      usernameForm: { new_username: '', current_password: '' },
      passwordForm: { current_password: '', new_password: '' },
      saving: '',
      error: '',
    }
  },
  computed: {
    user() {
      return auth.state.user
    },
    roleTitle() {
      return ROLES[this.user?.role] ?? this.user?.role
    },
  },
  methods: {
    formatDate,
    async run(kind, action, message) {
      this.saving = kind
      this.error = ''
      try {
        await action()
        notify(message)
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.saving = ''
      }
    },
    changeEmail() {
      return this.run(
        'email',
        async () => {
          const { data } = await http.patch('/auth/users/me/', { email: this.email.trim() })
          auth.state.user = data
          this.email = ''
        },
        'Email изменён.',
      )
    },
    changeUsername() {
      return this.run(
        'username',
        async () => {
          await http.post('/auth/users/set_username/', this.usernameForm)
          await auth.loadMe()
          this.usernameForm = { new_username: '', current_password: '' }
        },
        'Логин изменён.',
      )
    },
    changePassword() {
      return this.run(
        'password',
        async () => {
          await http.post('/auth/users/set_password/', this.passwordForm)
          this.passwordForm = { current_password: '', new_password: '' }
        },
        'Пароль изменён.',
      )
    },
    async logout() {
      await auth.logout()
      this.$router.push({ name: 'login' })
    },
  },
}
</script>
