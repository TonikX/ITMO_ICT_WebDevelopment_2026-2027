<script setup>
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useDisplay } from 'vuetify'
import { menu } from './router'
import { api, session, setToken, message } from './api'
const router = useRouter()
const { mdAndUp } = useDisplay()
const drawer = ref(mdAndUp.value)
watch(mdAndUp, wide => { drawer.value = wide })
const busy = ref(false)
watch(() => session.token, async token => {
  if (!token) return router.replace('/login')
  try {
    const user = await api.get('/auth/users/me/')
    if (token === session.token) session.user = user
  } catch (e) { session.notice = message(e) }
}, { immediate: !!session.token })
async function logout() {
  busy.value = true
  try { await api.post('/auth/token/logout/'); setToken(null) }
  catch (e) { session.notice = message(e) }
  finally { busy.value = false }
}
</script>
<template>
  <v-app>
    <template v-if="!$route.meta.public">
      <v-navigation-drawer v-model="drawer" :permanent="mdAndUp" :temporary="!mdAndUp" width="246" color="#152d49">
        <v-list nav class="px-3">
          <template v-for="[key,title,icon] in menu" :key="key">
            <div v-if="['books','analytics','profile'].includes(key)" class="group">
              {{ {books:'Библиотека',analytics:'Отчёты',profile:'Профиль'}[key] }}
            </div>
            <v-list-item :to="{name:key}" exact :title="title" :prepend-icon="'mdi-'+icon"/>
          </template>
        </v-list>
        <template #append>
          <v-list-item class="ma-3" prepend-icon="mdi-logout" :disabled="busy" title="Выйти" @click="logout"/>
        </template>
      </v-navigation-drawer>
      <v-app-bar flat height="66" class="topbar">
        <v-app-bar-nav-icon v-if="!mdAndUp" @click="drawer=!drawer" aria-label="Меню"/>
        <div class="px-5">{{ mdAndUp ? 'Рабочее место библиотекаря' : 'Библиотека' }}</div>
        <v-spacer/>
        <v-btn class="mr-3" prepend-icon="mdi-account-circle-outline" :to="{name:'profile'}">{{ session.user?.username || 'Профиль' }}</v-btn>
      </v-app-bar>
    </template>
    <v-main>
      <div :class="{page:!$route.meta.public}">
        <h1 v-if="!$route.meta.public && $route.name!=='home'">{{ $route.meta.title }}</h1>
        <RouterView :key="$route.path"/>
      </div>
    </v-main>
    <v-snackbar :model-value="!!session.notice" @update:model-value="session.notice=''" :timeout="4500">{{ session.notice }}</v-snackbar>
  </v-app>
</template>
