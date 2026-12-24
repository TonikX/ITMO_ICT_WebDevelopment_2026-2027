<template>
  <v-app>
    <v-app-bar color="primary" density="comfortable">
      <v-app-bar-title>Аэропорт</v-app-bar-title>
      <v-spacer />
      <v-btn to="/profile" variant="text">Личный кабинет</v-btn>
      <v-btn variant="text" @click="logout">Выйти</v-btn>
    </v-app-bar>

    <v-navigation-drawer permanent width="220">
      <v-list>
        <v-list-item to="/home" title="Главная" prepend-icon="mdi-home" />
        <v-list-item to="/flights" title="Рейсы" prepend-icon="mdi-airplane" />
        <v-list-item to="/aircrafts" title="Самолёты" prepend-icon="mdi-airplane-cog" />
        <v-list-item to="/employees" title="Сотрудники" prepend-icon="mdi-account-group" />
        <v-list-item to="/crews" title="Экипажи" prepend-icon="mdi-account-multiple" />
        <v-list-item to="/reports" title="Отчёты" prepend-icon="mdi-chart-bar" />
      </v-list>
    </v-navigation-drawer>

    <v-main>
      <v-container fluid>
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()

function logout() {
  auth.logout()
  router.push('/login')
}
</script>