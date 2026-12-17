<template>
  <v-app-bar color="white" elevation="0" height="72" border="b">
    <v-app-bar-nav-icon class="d-md-none" aria-label="Открыть меню" @click="emit('toggle-navigation')"/>
    <v-app-bar-title class="text-subtitle-1 font-weight-medium">{{ pageTitle }}</v-app-bar-title><v-spacer/>
    <v-btn to="/account" variant="text" prepend-icon="mdi-account-circle-outline" class="mr-1">{{ auth.user?.username || 'Профиль' }} · {{ roleLabel }}</v-btn>
    <v-btn icon="mdi-logout" variant="text" aria-label="Выйти" :loading="auth.loading" @click="signOut" class="mr-3"/>
  </v-app-bar>
</template>
<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
const emit = defineEmits<{ 'toggle-navigation': [] }>()
const auth = useAuthStore(), route = useRoute(), router = useRouter()
const pageTitle = computed(() => String(route.meta.title || 'ZooCare'))
const roleLabel = computed(() => {
  if (auth.user?.role === 'Admin') return 'АДМИНИСТРАТОР'
  if (auth.user?.role === 'Staff') return 'СОТРУДНИК'
  return auth.user?.role === 'Unassigned' ? 'НЕТ РОЛИ' : 'РОЛЬ НЕ ЗАГРУЖЕНА'
})
async function signOut() { await auth.logout(); await router.replace({ name: 'login' }) }
</script>
