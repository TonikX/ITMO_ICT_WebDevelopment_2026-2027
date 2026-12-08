<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errorText, request } from './api'
import { setToken, token } from './session'

const route = useRoute()
const router = useRouter()
const logoutError = ref('')
const loggingOut = ref(false)

watch(token, value => {
  if (!value && route.meta.restricted) {
    router.replace({ name: 'login' })
  }
})

async function logout() {
  logoutError.value = ''
  loggingOut.value = true
  try {
    await request('/auth/token/logout/', { method: 'POST' })
    setToken(null)
  } catch (error) {
    if (token.value) logoutError.value = errorText(error)
  } finally {
    loggingOut.value = false
  }
}
</script>

<template>
  <v-app>
    <a class="skip-link" href="#main-content">К содержимому</a>
    <header class="topbar">
      <div class="topbar-inner">
        <router-link class="brand" to="/">Завуч школы</router-link>
        <nav v-if="token" aria-label="Основная навигация" class="main-nav">
          <router-link to="/school/teachers" :class="{ active: route.path.startsWith('/school/') }">
            Данные школы
          </router-link>
          <router-link to="/analytics" active-class="active">Аналитика</router-link>
          <router-link to="/performance" active-class="active">Ведомость</router-link>
          <router-link to="/profile" active-class="active">Профиль</router-link>
        </nav>
        <v-btn v-if="token" variant="text" :loading="loggingOut" @click="logout">Выйти</v-btn>
      </div>
    </header>
    <v-main id="main-content" tabindex="-1">
      <div class="page">
        <v-alert v-if="logoutError && token" type="error" class="mb-4" role="alert">{{ logoutError }}</v-alert>
        <router-view v-slot="{ Component }">
          <component :is="Component" :key="route.path" />
        </router-view>
      </div>
    </v-main>
  </v-app>
</template>
