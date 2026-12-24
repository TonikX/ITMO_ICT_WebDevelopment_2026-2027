<template>
  <v-app-bar color="#300571" density="comfortable">
    <v-toolbar-title>Альпинистский клуб</v-toolbar-title>
    <v-spacer />
    <template v-if="auth.isAuthed">
      <v-btn to="/ascents">Восхождения</v-btn>
      <v-btn to="/mountains">Горы</v-btn>
      <v-btn v-if="auth.isAdmin" to="/climbers">Альпинисты</v-btn>
      <v-btn to="/incidents">Происшествия</v-btn>
      <v-btn to="/profile">Профиль</v-btn>
      <v-btn @click="onLogout">Выйти</v-btn>
    </template>
    <template v-else>
      <v-btn to="/login">Вход</v-btn>
      <v-btn to="/register">Регистрация</v-btn>
    </template>
  </v-app-bar>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { auth } from '@/stores/auth'

const router = useRouter()
async function onLogout() {
  await auth.logout()
  router.push('/login')
}
</script>