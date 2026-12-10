<script>
import { api, session, clearSession, errorMessage } from '../session.js'
export default {
  data() {
    const user = session.user || {}
    return { session, profile: { first_name: user.first_name, last_name: user.last_name, email: user.email },
      current: '', next: '', message: '', error: '', busy: false }
  },
  methods: {
    async save(password) {
      this.busy = true
      this.error = this.message = ''
      try {
        if (password) {
          await api.post('auth/users/set_password/', { current_password: this.current, new_password: this.next })
          await api.post('auth/token/logout/').catch(e => { if (e.response?.status !== 401) throw e })
          clearSession()
          await this.$router.push('/login')
        } else {
          const { data } = await api.patch('auth/users/me/', this.profile)
          session.user = data
          this.message = 'Профиль сохранён.'
        }
      } catch (error) { this.error = errorMessage(error) }
      finally { this.busy = false }
    },
  },
}
</script>
<template>
  <h1>Личный кабинет</h1>
  <p v-if="!session.user"><router-link to="/login">Войдите</router-link> или <router-link to="/register">создайте аккаунт</router-link>.</p>
  <template v-else>
    <p>{{ session.user.username }} · {{ session.user.is_staff ? 'Администратор' : 'Пользователь' }}</p>
    <form @submit.prevent="save(false)">
      <label>Имя<input v-model="profile.first_name" autocomplete="given-name" maxlength="150"></label>
      <label>Фамилия<input v-model="profile.last_name" autocomplete="family-name" maxlength="150"></label>
      <label>Электронная почта<input v-model="profile.email" type="email" autocomplete="email"></label>
      <v-btn type="submit" class="action" :disabled="busy">Сохранить профиль</v-btn>
    </form>
    <details><summary>Изменить пароль</summary>
      <form @submit.prevent="save(true)">
        <label>Текущий пароль<input v-model="current" type="password" autocomplete="current-password" required></label>
        <label>Новый пароль<input v-model="next" type="password" autocomplete="new-password" required></label>
        <v-btn type="submit" :disabled="busy">Изменить пароль</v-btn>
      </form>
    </details>
    <p v-if="message" role="status">{{ message }}</p><p v-if="error" role="alert">{{ error }}</p>
  </template>
</template>
