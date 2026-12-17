<template>
  <v-layout class="app-shell">
    <AppSidebar :model-value="sidebarVisible" @update:model-value="drawer = $event" />

    <v-main>
      <AppHeader @toggle-navigation="drawer = !drawer" />
      <div class="page-content">
        <router-view />
      </div>
    </v-main>
  </v-layout>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useDisplay } from 'vuetify'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppSidebar from '@/components/layout/AppSidebar.vue'

const drawer = ref(false)
const { mobile } = useDisplay()
// На больших экранах боковая панель всегда видна; на мобильных открывается кнопкой меню.
const sidebarVisible = computed(() => !mobile.value || drawer.value)
</script>

<style scoped>
.app-shell { min-height: 100vh; background: #f5f7fb; }
.page-content { min-height: calc(100vh - 72px); padding: 28px; }
@media (max-width: 600px) { .page-content { padding: 16px; } }
</style>
