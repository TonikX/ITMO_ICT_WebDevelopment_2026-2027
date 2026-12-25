<template>
  <v-app>
    <v-app-bar color="primary">
      <v-app-bar-title>Агентство «Луч»</v-app-bar-title>

      <template v-if="user && user.is_staff">
        <v-btn to="/clients">Заказчики</v-btn>
        <v-btn to="/catalog">Прайс-лист</v-btn>
        <v-btn to="/applications">Заявки</v-btn>
        <v-btn to="/payments">Платежи</v-btn>
        <v-btn to="/reports">Отчёты</v-btn>
      </template>

      <v-btn v-if="user" to="/profile">
        Профиль
      </v-btn>
    </v-app-bar>

    <v-main>
      <v-container>
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>

<script>
import api from '@/api'

export default {
  data() {
    return {
      user: null
    }
  },

  watch: {
    '$route.path': {
      immediate: true,
      handler() {
        this.loadUser()
      }
    }
  },

  methods: {
    async loadUser() {
      if (!sessionStorage.getItem('token')) {
        this.user = null
        return
      }

      try {
        const response = await api.get('auth/users/me/')
        this.user = response.data
      } catch (error) {
        this.user = null
      }
    }
  }
}
</script>