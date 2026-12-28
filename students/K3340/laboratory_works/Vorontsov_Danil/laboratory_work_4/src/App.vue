<script setup>
import { watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { user, run, error, busy, api, clearSession } from './api'
import Account from './Account.vue'

const menu = { ascents:'Восхождения', mountains:'Вершины', climbers:'Альпинисты',
  clubs:'Клубы', stats:'Статистика', report:'Отчёт', profile:'Профиль' }
const route = useRoute()
const router = useRouter()
watch(() => route.path, () => error.value = '')
if (sessionStorage.token) run(async () => user.value = await api('api/auth/users/me/'))

function logout() {
  run(async () => {
    try { await api('api/auth/token/logout/', 'POST') }
    finally { clearSession(); router.push('/') }
  })
}
</script>

<template>
  <v-app>
    <main>
      <header class="row">
        <svg width="34" height="28" viewBox="0 0 48 38" fill="none" stroke="#2155b7" stroke-width="3">
          <path d="M3 33 21 5 31 21 36 14 46 33Z M14 16 21 19 27 15 M31 21 24 33"/>
        </svg>
        <strong>Альпинистский клуб</strong>
        <span class="spacer"></span>
        <template v-if="user">{{ user.username }} <v-btn variant="outlined" @click="logout">Выйти</v-btn></template>
      </header>
      <nav v-if="user">
        <router-link v-for="(label,path) in menu" :key="path" :to="'/'+path">{{ label }}</router-link>
      </nav>
      <p v-if="error" role="alert">{{ error }}</p>
      <progress v-if="busy" aria-label="Загрузка"></progress>
      <router-view v-if="user || route.path === '/practice'" :key="route.path" />
      <Account v-else />
    </main>
  </v-app>
</template>
