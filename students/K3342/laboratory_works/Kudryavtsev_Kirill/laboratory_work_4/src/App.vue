<script setup>
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { Wheat, CircleUserRound, LogOut } from '@lucide/vue'
import { api, loadData, signOut, token, user } from './api'

const router = useRouter()
const links = [
  ['/trades', 'Торги'], ['/brokers', 'Конторы и брокеры'], ['/products', 'Товары'],
  ['/analytics', 'Аналитика'], ['/report', 'Отчёт'],
]
const loading = ref(false)
const error = ref('')

async function start() {
  loading.value = true
  error.value = ''
  try {
    const [profile] = await Promise.all([api('auth/users/me/'), loadData()])
    if (token.value) user.value = profile
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

watch(token, (value, previous) => {
  if (value) start()
  else if (previous) router.replace('/login')
}, { immediate: true })

async function logout() {
  try {
    await api('auth/token/logout/', 'POST')
    signOut()
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <v-app>
    <header v-if="token" class="top">
      <div class="wrap bar">
        <RouterLink to="/trades" class="brand"><Wheat />Биржа</RouterLink>
        <nav>
          <RouterLink v-for="[path, title] in links" :key="path" :to="path"
            :class="{ active: path === '/trades' && $route.path.startsWith('/lots/') }">
            {{ title }}
          </RouterLink>
        </nav>
        <RouterLink to="/profile" class="profile"><CircleUserRound /><span>{{ user?.username }}</span></RouterLink>
        <button class="icon" aria-label="Выйти" title="Выйти" @click="logout"><LogOut /></button>
      </div>
    </header>
    <v-main>
      <div v-if="token" class="wrap content">
        <p v-if="loading">Загрузка…</p>
        <div v-else-if="error" role="alert">
          {{ error }} <button class="link" @click="start">Повторить</button>
        </div>
        <RouterView v-else-if="user" :key="$route.path" />
      </div>
      <RouterView v-else-if="['/login', '/register'].includes($route.path)" :key="$route.path" />
    </v-main>
  </v-app>
</template>
