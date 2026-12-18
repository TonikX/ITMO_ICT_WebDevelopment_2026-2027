<template>
  <v-app>
    <v-app-bar color="indigo-darken-2" density="compact">
      <v-app-bar-nav-icon @click="drawer = !drawer" />
      <v-app-bar-title>Рекламное агентство «Луч»</v-app-bar-title>
      <v-spacer />
      <v-btn v-if="auth.token" to="/profile" variant="text">
        {{ auth.user?.username || 'Профиль' }}
      </v-btn>
      <v-btn v-else to="/login" variant="text">Вход</v-btn>
    </v-app-bar>

    <v-navigation-drawer v-model="drawer">
      <v-list nav density="compact">
        <v-list-item
          v-for="link in links"
          :key="link.to"
          :to="link.to"
          :title="link.title"
        />
      </v-list>
    </v-navigation-drawer>

    <v-main>
      <v-container fluid class="pa-4">
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>

<script>
import { auth } from '@/auth'

export default {
  name: 'App',
  data() {
    return {
      drawer: true,
      links: [
        { to: '/', title: 'Главная' },
        { to: '/services', title: 'Прайс-лист услуг' },
        { to: '/directories', title: 'Справочники' },
        { to: '/clients', title: 'Заказчики' },
        { to: '/executors', title: 'Исполнители' },
        { to: '/orders', title: 'Заявки' },
        { to: '/payments', title: 'Платёжные поручения' },
        { to: '/completed-works', title: 'Выполненные работы' },
        { to: '/analytics', title: 'Аналитика' },
        { to: '/reports', title: 'Отчёты' },
      ],
    }
  },
  computed: {
    auth() {
      return auth
    },
  },
}
</script>
