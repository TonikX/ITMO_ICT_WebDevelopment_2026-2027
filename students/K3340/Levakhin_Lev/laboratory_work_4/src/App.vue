<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { BookOpen, ChartNoAxesColumn, Handshake, LogOut, PawPrint, UserRound } from '@lucide/vue'
import { api, setToken, token } from './api.js'

const router = useRouter()
const route = useRoute()
const error = ref('')
const leaving = ref(false)
const navigation = [
  { to: '/animals', label: 'Животные', icon: PawPrint },
  { to: '/catalog', label: 'Справочники', icon: BookOpen },
  { to: '/leases', label: 'Аренда', icon: Handshake },
  { to: '/reports', label: 'Отчёты', icon: ChartNoAxesColumn },
]

watch(token, value => {
  if (!value && !route.meta.guest) router.replace('/login')
})

async function logout() {
  error.value = ''
  leaving.value = true
  try {
    await api('auth/token/logout/', { method: 'POST' })
    setToken(null)
  } catch (failure) {
    error.value = failure.message
  } finally {
    leaving.value = false
  }
}
</script>

<template>
  <v-app>
    <RouterView v-if="route.meta.guest" :key="route.path" />
    <div v-else class="shell">
      <aside class="sidebar">
        <RouterLink class="brand" to="/animals">
          <span class="brand-mark"><PawPrint :size="21" aria-hidden="true" /></span>
          <span>Северный сад<small>Учёт зоопарка</small></span>
        </RouterLink>
        <nav class="navigation" aria-label="Разделы зоопарка">
          <RouterLink
            v-for="item in navigation" :key="item.to" :to="item.to"
            :class="{ active: route.path.startsWith(item.to) }"
            :aria-current="route.path.startsWith(item.to) ? 'page' : undefined"
          >
            <component :is="item.icon" :size="18" aria-hidden="true" /> {{ item.label }}
          </RouterLink>
        </nav>
      </aside>

      <div class="workspace">
        <header class="topbar">
          <RouterLink class="account-link" to="/profile">
            <UserRound :size="17" aria-hidden="true" /> Профиль
          </RouterLink>
          <v-btn variant="text" size="small" :loading="leaving" @click="logout">
            <LogOut :size="16" class="button-icon" aria-hidden="true" /> Выйти
          </v-btn>
        </header>
        <main class="content" id="main">
          <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>
          <RouterView :key="route.path" />
        </main>
      </div>
    </div>
  </v-app>
</template>
