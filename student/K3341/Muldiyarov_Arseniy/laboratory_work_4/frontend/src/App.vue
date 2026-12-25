<script setup>
import { watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { auth } from './auth'

const router = useRouter()
const route = useRoute()
watch(() => auth.user, user => {
  if (!user && route.meta.auth) router.replace({ name: 'login', query: { next: route.fullPath } })
})
</script>
<template>
  <v-app>
    <header class="shelf-header">
      <div class="nav-inner">
        <RouterLink to="/" class="brand"><span class="brand-mark">G</span> GameShelf</RouterLink>
        <nav class="nav-links" aria-label="Основное меню">
          <RouterLink to="/">Каталог</RouterLink>
          <RouterLink to="/library">Моя библиотека</RouterLink>
          <RouterLink to="/stats">Статистика</RouterLink>
          <RouterLink v-if="auth.user?.is_staff" to="/manage">Управление</RouterLink>
        </nav>
        <v-btn v-if="auth.user" to="/profile" variant="tonal" color="secondary">{{ auth.user.username }}</v-btn>
        <v-btn v-else to="/login" color="primary" variant="flat">Войти</v-btn>
      </div>
    </header>
    <v-main>
      <main class="page-shell">
        <router-view :key="$route.path" />
      </main>
    </v-main>
    <footer class="shelf-footer">GameShelf · библиотека видеоигр</footer>
  </v-app>
</template>
