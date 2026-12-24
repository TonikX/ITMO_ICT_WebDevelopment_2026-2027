<template>
  <MainLayout v-if="auth.isAuthenticated && !isPublic" />
  <router-view v-else />
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import MainLayout from '@/layouts/MainLayout.vue'

const route = useRoute()
const auth = useAuthStore()
const isPublic = computed(() => route.meta.public)
</script>