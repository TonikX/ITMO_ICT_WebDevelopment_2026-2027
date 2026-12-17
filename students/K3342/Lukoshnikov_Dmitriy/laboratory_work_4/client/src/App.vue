<script setup>
import { useRouter, useRoute } from 'vue-router'
import { groups } from './router'
import { api, user, busy, failure, refresh, forget, notice, errorText } from './api'

const route = useRoute()
const router = useRouter()
const links = [['Обзор', ['']], ['Товары', groups[0]], ['Торги', groups[1]], ['Сделки', groups[2]], ['Брокеры', groups[3]], ['Аналитика', ['reports']]]

async function logout() {
  try {
    await api.post('auth/token/logout/')
    forget()
    router.replace('/login')
  } catch(e) { notice.value = errorText(e) }
}
</script>

<template>
  <v-app>
    <header>
      <div class="container row">
        <router-link class="title" to="/">Товарно-сырьевая биржа</router-link>
        <div v-if="user" class="row push">
          <router-link to="/profile">{{ user.username }} · Профиль</router-link>
          <button @click="logout">Выйти</button>
        </div>
      </div>
    </header>
    <nav v-if="user?.is_staff && !['/hi','/warriors'].includes(route.path)">
      <div class="container">
        <router-link v-for="[title,names] in links" :key="title" :to="'/'+names[0]" :class="{active:names.includes(route.path.slice(1))}">{{ title }}</router-link>
        <button class="push" :disabled="busy" @click="refresh">Обновить</button>
      </div>
    </nav>
    <v-progress-linear v-if="busy" indeterminate color="primary"/>
    <main class="container">
      <p v-if="failure" class="error">{{ failure }} Нажмите «Обновить».</p>
      <router-view v-if="user || ['/login','/register','/hi','/warriors'].includes(route.path)" :key="route.path"/>
    </main>
    <v-snackbar :model-value="!!notice" @update:model-value="notice=''" :timeout="3200">{{ notice }}</v-snackbar>
  </v-app>
</template>
