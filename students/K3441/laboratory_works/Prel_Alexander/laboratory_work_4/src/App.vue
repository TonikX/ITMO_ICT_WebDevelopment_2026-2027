<script>
import { session, clearSession, api, errorMessage } from './session.js'
export default {
  props: { startupError: String },
  data() {
    return { session, error: this.startupError, busy: false }
  },
  watch: {
    'session.user'(user) {
      if (!user && this.$route.meta.staff) this.$router.replace('/login')
    },
  },
  methods: {
    async logout() {
      this.busy = true
      try {
        await api.post('auth/token/logout/')
        clearSession()
        this.error = ''
        await this.$router.push('/login')
      } catch (error) {
        this.error = errorMessage(error)
      } finally {
        this.busy = false
      }
    },
  },
}
</script>
<template>
  <v-app>
    <header>
      <div class="bar">
        <router-link class="brand" to="/">Гостиница</router-link>
        <nav aria-label="Навигация">
          <template v-if="session.user?.is_staff">
            <router-link to="/rooms">Номера</router-link>
            <router-link to="/guests">Гости</router-link>
            <router-link to="/staff">Сотрудники</router-link>
            <router-link to="/quarter">Отчёт</router-link>
          </template>
          <router-link v-if="session.user" to="/profile">Мой профиль</router-link>
          <button v-if="session.user" :disabled="busy" @click="logout">Выйти</button>
          <router-link v-else to="/login">Войти</router-link>
        </nav>
      </div>
    </header>
    <v-main
      ><main class="sheet">
        <p v-if="error" role="alert">{{ error }}</p>
        <router-view v-if="!$route.meta.staff || session.user?.is_staff" v-slot="{ Component }">
          <component :is="Component" :key="$route.path + (session.user?.id ?? '')" />
        </router-view>
      </main>
      <footer><router-link to="/hi">Практика 4.2 · Воины</router-link></footer></v-main
    >
  </v-app>
</template>
