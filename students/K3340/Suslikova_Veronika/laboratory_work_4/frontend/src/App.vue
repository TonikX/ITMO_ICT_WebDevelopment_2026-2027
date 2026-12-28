<template>
  <v-app>
    <v-app-bar v-if="session.me" color="primary">
      <v-btn to="/">Кабинет</v-btn>
      <v-btn v-if="session.me.is_admin || session.me.managed_department" to="/employees">Сотрудники</v-btn>
      <v-btn to="/projects">Проекты</v-btn>
      <v-btn to="/tasks">Задачи</v-btn>
      <v-btn v-if="session.me.is_admin" to="/accounts">Пользователи</v-btn>
      <v-spacer />
      <v-btn @click="logout">Выйти</v-btn>
    </v-app-bar>
    <v-main><v-container><router-view :key="$route.path" /></v-container></v-main>
  </v-app>
</template>
<script setup>
import { useRouter } from 'vue-router'
import { api, session, clear } from '@/api'
const router = useRouter()
async function logout() {
  try { await api.post('/auth/token/logout/') } finally { clear(); router.push('/login') }
}
</script>
