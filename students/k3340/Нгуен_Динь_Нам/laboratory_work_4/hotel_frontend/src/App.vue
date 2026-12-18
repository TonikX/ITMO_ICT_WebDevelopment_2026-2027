<template>
  <v-app>
    <v-app-bar color="#263B50">
      <v-app-bar-title>
        Управление гостиницей
      </v-app-bar-title>

      <template v-if="isAuthenticated">
        <v-btn to="/">
          Главная
        </v-btn>

        <v-menu>
          <template #activator="{ props }">
            <v-btn v-bind="props">
              Разделы
            </v-btn>
          </template>

          <v-list>
            <v-list-item
              v-for="item in menuItems"
              :key="item.path"
              :to="item.path"
              :title="item.name"
            />
          </v-list>
        </v-menu>

        <v-btn to="/profile">
          Личный кабинет
        </v-btn>
      </template>
    </v-app-bar>

    <v-main>
      <router-view />
    </v-main>
  </v-app>
</template>

<script>
import { auth } from './services/api'

export default {
  data() {
    return {
      menuItems: [
        { name: 'Номера', path: '/rooms' },
        { name: 'Заселение и выселение', path: '/stays' },
        { name: 'Клиенты', path: '/clients' },
        { name: 'Сотрудники', path: '/employees' },
        { name: 'График уборки', path: '/cleaning-schedules' },
        { name: 'Аналитика', path: '/analytics' },
        { name: 'Отчёты', path: '/reports' },
      ],
    }
  },

  computed: {
    isAuthenticated() {
      return Boolean(auth.token)
    },
  },
}
</script>