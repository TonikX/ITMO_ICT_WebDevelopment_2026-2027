<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { navigation } from './router.js'
import { logout, session } from './session.js'

const router = useRouter()
const expanded = ref(false)

async function leave() {
  try {
    await logout()
    session.notice = 'Вы вышли из системы.'
  } catch {
    session.notice = 'Сеанс в браузере закрыт. Сервер не подтвердил отзыв токена.'
  }
  expanded.value = false
  await router.replace('/login')
}
</script>

<template>
  <v-app>
    <div v-if="session.authenticated" class="shell">
      <aside class="sidebar">
        <RouterLink class="brand" to="/" @click="expanded = false">
          <span class="brand-mark" aria-hidden="true">Б</span>
          <span>Библиотека<small>Рабочее место</small></span>
        </RouterLink>
        <button type="button" class="menu-toggle" :aria-expanded="expanded" aria-controls="main-nav" @click="expanded = !expanded">
          Разделы
        </button>
        <nav id="main-nav" aria-label="Разделы библиотеки" :class="{ expanded }">
          <RouterLink v-for="item in navigation" :key="item.path" :to="item.path" @click="expanded = false">{{ item.title }}</RouterLink>
          <button type="button" class="logout" @click="leave">Выйти</button>
        </nav>
      </aside>
      <v-main class="page"><RouterView :key="$route.path" /></v-main>
    </div>
    <v-main v-else class="auth-page"><RouterView :key="$route.path" /></v-main>
  </v-app>
</template>
