<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { token, user, setToken, api, load, db, termId } from './api'
import { sections } from './router'

const route = useRoute(),
  router = useRouter()
const loading = ref(false)
const error = ref('')
const resources = {
  schedule: ['terms', 'teachers', 'rooms', 'subjects', 'lessons'],
  classes: ['terms', 'teachers', 'students', 'subjects', 'enrollments'],
  students: ['students'],
  teachers: ['teachers', 'rooms'],
  rooms: ['rooms'],
  subjects: ['subjects'],
  grades: ['terms', 'students', 'subjects', 'enrollments', 'grades'],
  analytics: ['terms'],
}

async function init() {
  const page = route.path
  if (!token.value) return
  loading.value = true
  error.value = ''
  try {
    if (!user.value) user.value = await api('/auth/users/me/')
    if (!user.value.is_staff && route.name !== 'profile') return router.replace('/profile')
    const keys = resources[route.name]
    if (keys) await load(...keys)
  } catch (e) {
    if (page === route.path) error.value = e.message
  } finally {
    if (page === route.path) loading.value = false
  }
}
watch(() => route.path, init, { immediate: true })
watch(token, value => {
  if (!value) router.replace('/login')
})
async function logout() {
  try {
    await api('/auth/token/logout/', 'POST')
    setToken(null)
  } catch (e) {
    error.value = e.message
  }
}
</script>
<template>
  <v-app>
    <v-main>
      <template v-if="token">
        <div class="shell">
          <header>
            <RouterLink class="brand" :to="!user?.is_staff ? '/profile' : '/schedule'"
              ><span class="logo">З</span>Завуч школы</RouterLink
            >
            <RouterLink class="account" to="/profile">{{ user?.username }}</RouterLink>
            <v-btn variant="outlined" @click="logout">Выйти</v-btn>
          </header>
          <nav v-if="user?.is_staff">
            <RouterLink v-for="(label, key) in sections" :key="key" :to="'/' + key">{{
              label
            }}</RouterLink>
          </nav>
          <v-progress-linear v-if="loading" indeterminate color="primary" />
          <v-alert v-else-if="error" type="error" :icon="false"
            >{{ error }} <button @click="init">Повторить</button></v-alert
          >
          <v-alert v-else-if="user && !user.is_staff" :icon="false"
            >Школьные данные доступны только завучу. Профиль доступен всем пользователям.</v-alert
          >
          <template v-if="!loading && !error && user">
            <div class="titlebar">
              <h1>
                {{ sections[route.name] || (route.name === 'profile' ? 'Профиль' : 'Практика 4.2') }}
              </h1>
              <select
                v-if="
                  ['schedule', 'classes', 'grades', 'analytics'].includes(route.name) && db.terms?.length
                "
                v-model="termId"
                aria-label="Класс и четверть"
              >
                <option v-for="t in db.terms" :key="t.id" :value="t.id">
                  {{ t.code }} · {{ t.quarter }} четверть · {{ t.year }}/{{ t.year + 1 }}
                </option>
              </select>
            </div>
            <RouterView :key="route.path" />
          </template>
        </div>
      </template>
      <RouterView v-else-if="['login', 'register'].includes(route.name)" :key="route.path" />
    </v-main>
  </v-app>
</template>
