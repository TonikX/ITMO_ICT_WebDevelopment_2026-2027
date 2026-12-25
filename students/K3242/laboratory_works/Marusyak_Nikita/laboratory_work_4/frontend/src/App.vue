<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { authToken, logout } from './services/auth'
import { navigation } from './config/navigation'

const router = useRouter()
const drawer = ref(true)
const error = ref('')

async function exit() {
  try {
    await logout()
    router.push('/login')
  } catch {
    error.value = 'Не удалось завершить сеанс'
  }
}
</script>

<template>
  <v-app>
    <v-app-bar color="indigo-darken-4">
      <v-app-bar-nav-icon
        v-if="authToken"
        @click="drawer = !drawer"
      />
      <v-app-bar-title>
        <v-icon start>mdi-shield-check</v-icon>
        Страхование
      </v-app-bar-title>

      <template v-if="!authToken">
        <v-btn to="/">Главная</v-btn>
        <v-btn to="/register">Регистрация</v-btn>
        <v-btn to="/login">Войти</v-btn>
      </template>

      <template v-else>
        <v-btn to="/profile">Личный кабинет</v-btn>
        <v-btn @click="exit">Выйти</v-btn>
      </template>
    </v-app-bar>

    <v-navigation-drawer v-if="authToken" v-model="drawer">
      <v-list nav color="indigo-darken-4">
        <v-list-item
          v-for="item in navigation"
          :key="item.to"
          :title="item.title"
          :to="item.to"
          :prepend-icon="item.icon"
          exact
        />
      </v-list>
    </v-navigation-drawer>

    <v-main class="bg-grey-lighten-4">
      <v-alert v-if="error" type="error">{{ error }}</v-alert>
      <router-view :key="$route.path" />
    </v-main>
  </v-app>
</template>
