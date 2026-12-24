<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from './stores/auth'

const router = useRouter()
const { user, isAuthenticated, fetchMe, logout } = useAuth()

const drawer = ref(true)

const navItems = [
  { title: 'Главная', icon: 'mdi-view-dashboard', to: '/' },
  { title: 'Номерной фонд', icon: 'mdi-bed', to: '/rooms' },
  { title: 'Клиенты', icon: 'mdi-account-group', to: '/clients' },
  { title: 'Проживания', icon: 'mdi-key-variant', to: '/stays' },
  { title: 'Сотрудники', icon: 'mdi-badge-account', to: '/staff' },
  { title: 'Расписание уборки', icon: 'mdi-broom', to: '/schedule' },
  { title: 'Аналитика и отчёт', icon: 'mdi-chart-box', to: '/analytics' },
  { title: 'Профиль', icon: 'mdi-account-cog', to: '/profile' },
]

async function handleLogout() {
  await logout()
  router.push({ name: 'login' })
}

onMounted(() => {
  if (isAuthenticated.value && !user.value) {
    fetchMe().catch(() => {})
  }
})

watch(isAuthenticated, (loggedIn) => {
  if (loggedIn && !user.value) {
    fetchMe().catch(() => {})
  }
})
</script>

<template>
  <v-app>
    <template v-if="isAuthenticated">
      <v-navigation-drawer v-model="drawer" width="250">
        <v-list-item
          class="py-4"
          prepend-icon="mdi-domain"
          title="Гостиница"
          subtitle="Панель администратора"
        />
        <v-divider />
        <v-list density="compact" nav class="mt-2">
          <v-list-item
            v-for="item in navItems"
            :key="item.to"
            :to="item.to"
            :prepend-icon="item.icon"
            :title="item.title"
            color="primary"
          />
        </v-list>
      </v-navigation-drawer>

      <v-app-bar color="primary" density="comfortable" elevation="1">
        <v-app-bar-nav-icon @click="drawer = !drawer" />
        <v-app-bar-title>Администратор гостиницы</v-app-bar-title>
        <v-spacer />
        <v-btn variant="text" to="/profile" prepend-icon="mdi-account-circle">
          {{ user?.username || 'Профиль' }}
        </v-btn>
        <v-btn variant="text" prepend-icon="mdi-logout" @click="handleLogout">
          Выйти
        </v-btn>
      </v-app-bar>

      <v-main class="bg-background">
        <v-container fluid class="pa-5">
          <router-view />
        </v-container>
      </v-main>
    </template>

    <template v-else>
      <v-main class="bg-background d-flex align-center justify-center">
        <v-container>
          <router-view />
        </v-container>
      </v-main>
    </template>
  </v-app>
</template>