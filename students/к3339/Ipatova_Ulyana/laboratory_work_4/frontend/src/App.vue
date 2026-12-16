<script setup>
import AppNotification from './components/AppNotification.vue'
</script>

<template>
  <v-app>
    <router-view />
    <AppNotification />
  </v-app>
</template>
