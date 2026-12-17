<template>
  <v-app>
    <v-app-bar>
      <v-toolbar-title>Администратор гостиницы</v-toolbar-title>
      <template v-if="authed">
        <v-btn to="/rooms">Номера</v-btn>
        <v-btn to="/clients">Клиенты</v-btn>
        <v-btn to="/employees">Служащие</v-btn>
        <v-btn to="/stays">Проживания</v-btn>
        <v-btn to="/cleaning">Уборки</v-btn>
        <v-btn to="/reports">Отчёты</v-btn>
        <v-btn to="/profile">Профиль</v-btn>
      </template>
    </v-app-bar>
    <v-main>
      <router-view />
    </v-main>
  </v-app>
</template>

<script>
import { isAuthenticated } from '@/auth'

export default {
  name: 'App',
  computed: {
    authed() {
      return isAuthenticated.value
    }
  }
}
</script>
