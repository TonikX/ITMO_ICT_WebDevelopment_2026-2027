<script>
import { api, apiError, refreshProfile, session, setToken, tokenConfig } from '../api.js'
import { emailRule, passwordRule, required, usernameRule } from '../validation.js'

export default {
  data() {
    return {
      session, refreshProfile, required, emailRule, usernameRule, passwordRule,
      email: '', username: '', usernamePassword: '',
      currentPassword: '', newPassword: '', confirmation: '',
      busy: '', feedback: {},
    }
  },
  watch: {
    'session.profile.email': {
      immediate: true,
      handler(email) {
        this.email = email || ''
      },
    },
  },
  methods: {
    matchingPassword(value) {
      return value === this.newPassword || 'Пароли должны совпадать.'
    },
    async save(form, request, updateProfile, message) {
      if (this.busy) return
      this.busy = form
      this.feedback[form] = null
      try {
        const { valid } = await this.$refs[form].validate()
        if (!valid) return
        const { data } = await request()
        updateProfile(data)
        await this.$nextTick()
        this.$refs[form].resetValidation()
        this.feedback[form] = { type: 'success', text: message }
      } catch (error) {
        this.feedback[form] = { type: 'error', text: apiError(error) }
      } finally {
        this.busy = ''
      }
    },
    saveEmail() {
      return this.save('email', () => api.patch('/auth/users/me/', {
        email: this.email.trim(),
      }, tokenConfig()), (profile) => {
        session.profile = profile
      }, 'Электронная почта обновлена.')
    },
    saveUsername() {
      const username = this.username.trim()
      return this.save('username', () => api.post('/auth/users/set_username/', {
        new_username: username,
        current_password: this.usernamePassword,
      }, tokenConfig()), () => {
        session.profile = { ...session.profile, username }
        this.username = ''
        this.usernamePassword = ''
      }, 'Логин обновлён.')
    },
    savePassword() {
      return this.save('password', () => api.post('/auth/users/set_password/', {
        current_password: this.currentPassword,
        new_password: this.newPassword,
      }, tokenConfig()), () => {
        this.currentPassword = ''
        this.newPassword = ''
        this.confirmation = ''
      }, 'Пароль изменён.')
    },
    async signOut() {
      if (this.busy) return
      this.busy = 'logout'
      this.feedback.logout = null
      try {
        await api.post('/auth/token/logout/', null, tokenConfig())
        setToken('')
      } catch (error) {
        this.feedback.logout = { text: apiError(error) }
      } finally {
        this.busy = ''
      }
    },
  },
}
</script>

<template>
  <h1 class="page-title">Личный кабинет</h1>
  <v-card class="panel mb-5" variant="outlined" rounded="lg">
    <v-progress-linear v-if="session.profileLoading" indeterminate color="primary" aria-label="Загрузка профиля" />
    <v-card-title>Данные аккаунта</v-card-title>
    <v-card-text>
      <dl v-if="session.profile" class="profile">
        <div><dt>Логин</dt><dd>{{ session.profile.username }}</dd></div>
        <div><dt>Электронная почта</dt><dd>{{ session.profile.email || 'Не указана' }}</dd></div>
      </dl>
      <v-alert v-if="session.profileError" class="mb-3" type="error" variant="tonal" role="alert">
        {{ session.profileError }}
      </v-alert>
      <v-alert v-if="feedback.logout" class="mt-3" type="error" variant="tonal" role="alert">
        {{ feedback.logout.text }}
      </v-alert>
    </v-card-text>
    <v-card-actions class="px-4 pb-4">
      <v-btn v-if="session.profileError" class="action" color="primary" variant="text" @click="refreshProfile">
        Обновить профиль
      </v-btn>
      <v-btn class="action" prepend-icon="mdi-logout" :loading="busy === 'logout'" :disabled="!!busy"
        color="primary" variant="outlined" @click="signOut">
        Выйти
      </v-btn>
    </v-card-actions>
  </v-card>

  <v-row v-if="session.profile">
    <v-col cols="12" sm="6" lg="4">
      <v-card class="panel h-100" variant="outlined" rounded="lg" tag="section" aria-label="Изменить почту">
        <v-card-title>Электронная почта</v-card-title>
        <v-card-text>
          <v-form ref="email" novalidate validate-on="submit lazy" @submit.prevent="saveEmail">
            <v-text-field v-model="email" label="Новая электронная почта" type="email"
              autocomplete="email" :rules="[required, emailRule]" variant="outlined" density="comfortable" required />
            <v-alert v-if="feedback.email" class="mb-4" :type="feedback.email.type" variant="tonal" :role="feedback.email.type === 'error' ? 'alert' : 'status'">
              {{ feedback.email.text }}
            </v-alert>
            <v-btn class="action" type="submit" color="primary" variant="flat" :loading="busy === 'email'" :disabled="!!busy">
              Сохранить почту
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-col>
    <v-col cols="12" sm="6" lg="4">
      <v-card class="panel h-100" variant="outlined" rounded="lg" tag="section" aria-label="Изменить логин">
        <v-card-title>Изменение логина</v-card-title>
        <v-card-text>
          <v-form ref="username" novalidate validate-on="submit lazy" @submit.prevent="saveUsername">
            <v-text-field v-model="username" label="Новый логин" autocomplete="username"
              :rules="[required, usernameRule]" variant="outlined" density="comfortable" required />
            <v-text-field v-model="usernamePassword" label="Текущий пароль" type="password"
              autocomplete="current-password" :rules="[required]" variant="outlined" density="comfortable" required />
            <v-alert v-if="feedback.username" class="mb-4" :type="feedback.username.type" variant="tonal" :role="feedback.username.type === 'error' ? 'alert' : 'status'">
              {{ feedback.username.text }}
            </v-alert>
            <v-btn class="action" type="submit" color="primary" variant="flat" :loading="busy === 'username'" :disabled="!!busy">
              Сохранить логин
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-col>
    <v-col cols="12" sm="6" lg="4">
      <v-card class="panel h-100" variant="outlined" rounded="lg" tag="section" aria-label="Изменить пароль">
        <v-card-title>Смена пароля</v-card-title>
        <v-card-text>
          <v-form ref="password" novalidate validate-on="submit lazy" @submit.prevent="savePassword">
            <v-text-field v-model="currentPassword" label="Текущий пароль" type="password"
              autocomplete="current-password" :rules="[required]" variant="outlined" density="comfortable" required />
            <v-text-field v-model="newPassword" label="Новый пароль" type="password"
              autocomplete="new-password" :rules="[required, passwordRule]" variant="outlined" density="comfortable" required />
            <v-text-field v-model="confirmation" label="Подтверждение нового пароля" type="password"
              autocomplete="new-password" :rules="[required, matchingPassword]" variant="outlined" density="comfortable" required />
            <v-alert v-if="feedback.password" class="mb-4" :type="feedback.password.type" variant="tonal" :role="feedback.password.type === 'error' ? 'alert' : 'status'">
              {{ feedback.password.text }}
            </v-alert>
            <v-btn class="action" type="submit" color="primary" variant="flat" :loading="busy === 'password'" :disabled="!!busy">
              Сменить пароль
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<style scoped>
.profile { display: flex; flex-wrap: wrap; gap: .75rem 3rem; }
.profile dt { margin-bottom: .15rem; color: #53665e; }
.profile dd { overflow-wrap: anywhere; font-weight: 600; }
</style>
