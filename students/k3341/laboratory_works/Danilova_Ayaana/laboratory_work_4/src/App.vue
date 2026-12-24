<script setup lang="ts">
import { useRoute } from 'vue-router'
import MainNavigation from '@/components/MainNavigation.vue'
import { useAuth } from '@/composables/useAuth'

const route = useRoute()
const { token } = useAuth()
</script>

<template>
  <v-app>
    <header class="masthead">
      <RouterLink class="brand" to="/" aria-label="Типография, главная страница">
        <span class="brand-mark" aria-hidden="true">Т</span>
        <span>Типография</span>
      </RouterLink>
      <v-btn v-if="token && !route.meta.guest" to="/profile" variant="text" color="primary"
        >Профиль</v-btn
      >
    </header>
    <v-main>
      <div :class="route.meta.guest ? 'auth-layout' : 'workspace'">
        <MainNavigation v-if="token && !route.meta.guest" />
        <div :class="route.meta.guest ? 'auth-content' : 'workspace-content'"><RouterView /></div>
      </div>
    </v-main>
  </v-app>
</template>
