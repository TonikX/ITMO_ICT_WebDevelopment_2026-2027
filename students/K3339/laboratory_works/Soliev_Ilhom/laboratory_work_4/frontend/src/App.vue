<template>
  <v-app>
    <template v-if="isAuthenticated">
      <v-navigation-drawer v-model="drawer" class="no-print">
        <v-list-item
          prepend-icon="mdi-egg"
          title="Птицефабрика"
          subtitle="ЛР4 · вариант 7"
          class="py-4"
        />
        <v-divider />
        <v-list nav density="comfortable">
          <v-list-item
            v-for="item in menu"
            :key="item.to"
            :to="item.to"
            :prepend-icon="item.icon"
            :title="item.title"
          />
        </v-list>
      </v-navigation-drawer>

      <v-app-bar color="primary" class="no-print">
        <v-app-bar-nav-icon @click="drawer = !drawer" />
        <v-app-bar-title>{{ route.meta.title }}</v-app-bar-title>
        <v-chip v-if="user" class="mr-2" variant="outlined" prepend-icon="mdi-account">
          {{ user.username }} · {{ roleTitle }}
        </v-chip>
        <v-btn icon="mdi-logout" title="Выйти" @click="logout" />
      </v-app-bar>
    </template>

    <v-main>
      <router-view />
    </v-main>

    <v-snackbar v-model="snackbar.show" :color="snackbar.color" timeout="4000">
      {{ snackbar.text }}
    </v-snackbar>
  </v-app>
</template>

<script>
import { auth } from '@/stores/auth'
import { snackbar } from '@/stores/notify'
import { ROLES } from '@/utils/format'

export default {
  name: 'App',
  data() {
    return {
      snackbar,
      drawer: null,
      menu: [
        { to: '/workshops', title: 'Цехи и клетки', icon: 'mdi-warehouse' },
        { to: '/chickens', title: 'Куры', icon: 'mdi-bird' },
        { to: '/daily', title: 'Ежедневный учёт', icon: 'mdi-clipboard-check-outline' },
        { to: '/breeds', title: 'Породы и рационы', icon: 'mdi-food-drumstick-outline' },
        { to: '/employees', title: 'Работники', icon: 'mdi-account-group' },
        { to: '/analytics', title: 'Аналитика', icon: 'mdi-chart-bar' },
        { to: '/report', title: 'Месячный отчёт', icon: 'mdi-file-chart-outline' },
        { to: '/profile', title: 'Профиль', icon: 'mdi-account-cog' },
      ],
    }
  },
  computed: {
    isAuthenticated() {
      return auth.isAuthenticated.value
    },
    route() {
      return this.$route
    },
    user() {
      return auth.state.user
    },
    roleTitle() {
      return ROLES[this.user?.role] ?? this.user?.role
    },
  },
  methods: {
    async logout() {
      await auth.logout()
      this.$router.push({ name: 'login' })
    },
  },
}
</script>
