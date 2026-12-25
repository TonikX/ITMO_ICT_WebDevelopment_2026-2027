<template>
  <v-app>
    <v-navigation-drawer
      v-if="authState.isAuthenticated"
      v-model="drawer"
      width="245"
      color="white"
      style="border-right: 1px solid #EAE5DC;"
    >
      <div class="pa-5" style="border-bottom: 1px solid #EAE5DC;">
        <div style="font-size: 16px; font-weight: 700; color: #181A1B;">KASUMORI</div>
        <div style="font-size: 10px; font-weight: 700; color: #75716B; letter-spacing: 0.8px;">
          FOREST RESIDENCE
        </div>
      </div>

      <v-list nav density="comfortable" class="pa-3">
        <v-list-item
          v-for="item in menuItems"
          :key="item.to"
          :to="item.to"
          :prepend-icon="item.icon"
          :title="item.title"
          color="#3A4D39"
          rounded="lg"
          class="mb-1"
        />
      </v-list>
    </v-navigation-drawer>

    <v-app-bar flat color="white" style="border-bottom: 1px solid #EAE5DC;" height="64">
      <v-app-bar-nav-icon v-if="authState.isAuthenticated" @click="drawer = !drawer" />
      <v-app-bar-title v-if="!authState.isAuthenticated" style="font-weight: 700; color: #181A1B;">
        KASUMORI • FOREST RESIDENCE
      </v-app-bar-title>
      <v-spacer />

      <template v-if="authState.isAuthenticated">
        <v-btn to="/profile" variant="text" class="text-none font-weight-medium" color="#4B4843" prepend-icon="mdi-account-circle">
          {{ authState.user?.username || 'Профиль' }}
        </v-btn>
        <v-btn class="kasumori-btn-outline ml-2 mr-3" height="36" @click="handleLogout">
          Выйти
        </v-btn>
      </template>

      <template v-else>
        <v-btn to="/login" variant="text" class="text-none font-weight-semibold" color="#3A4D39">
          Вход
        </v-btn>
        <v-btn to="/register" class="kasumori-btn ml-2 mr-3" height="36">
          Регистрация
        </v-btn>
      </template>
    </v-app-bar>

    <v-main style="background-color: #FAF8F5;">
      <v-container class="py-8" style="max-width: 1140px;">
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { authState, fetchCurrentUser, logoutUser, setToken } from '@/services/auth'

const router = useRouter()
const drawer = ref(true)

const menuItems = [
  { title: 'Главная', to: '/', icon: 'mdi-view-dashboard-outline' },
  { title: 'Проживания', to: '/stays', icon: 'mdi-key-variant' },
  { title: 'Номера', to: '/rooms', icon: 'mdi-bed-outline' },
  { title: 'Клиенты', to: '/clients', icon: 'mdi-account-group-outline' },
  { title: 'Служащие', to: '/employees', icon: 'mdi-badge-account-outline' },
  { title: 'Расписание уборки', to: '/schedules', icon: 'mdi-calendar-check-outline' },
  { title: 'Квартальный отчёт', to: '/reports', icon: 'mdi-chart-box-outline' },
  { title: 'Справочники', to: '/references', icon: 'mdi-book-open-outline' },
  { title: 'Профиль', to: '/profile', icon: 'mdi-account-cog-outline' },
]

onMounted(async () => {
  if (authState.isAuthenticated && !authState.user) {
    try {
      await fetchCurrentUser()
    } catch {
      setToken(null)
      router.push('/login')
    }
  }
})

async function handleLogout() {
  await logoutUser()
  router.push('/login')
}
</script>