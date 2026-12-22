<script setup>
import { onMounted, ref } from 'vue'
import AccountAccess from './AccountAccess.vue'
import AccountProfile from './AccountProfile.vue'
import School from './School.vue'
import { request } from './api'

const profileOpen = ref(false)
const storageKey = 'school-token'
const token = ref(sessionStorage.getItem(storageKey))
const user = ref(null)
const busy = ref(false)
const error = ref('')

function clearSession() {
  profileOpen.value = false
  sessionStorage.removeItem(storageKey)
  token.value = null
  user.value = null
}

async function restoreSession() {
  if (!token.value) return
  busy.value = true
  error.value = ''
  try {
    user.value = await request('/auth/users/me/', { token: token.value })
  } catch (reason) {
    if (reason.status === 401) clearSession()
    else error.value = reason.message
  } finally {
    busy.value = false
  }
}

function signIn(newToken, profile) {
  sessionStorage.setItem(storageKey, newToken)
  token.value = newToken
  user.value = profile
}

async function signOut() {
  busy.value = true
  error.value = ''
  try {
    await request('/auth/token/logout/', { method: 'POST', token: token.value })
    clearSession()
  } catch (reason) {
    if (reason.status === 401) clearSession()
    else error.value = reason.message
  } finally {
    busy.value = false
  }
}

onMounted(restoreSession)
</script>

<template>
  <v-app>
    <header class="masthead">
      <div class="masthead-inner">
        <span class="brand">Завуч школы</span>
        <div v-if="user">
          <v-btn variant="text" @click="profileOpen = !profileOpen">{{ profileOpen ? 'К школе' : 'Профиль' }}</v-btn>
          <v-btn variant="text" :loading="busy" @click="signOut">Выйти</v-btn>
        </div>
      </div>
    </header>
    <v-main :class="user && !profileOpen ? 'workspace' : 'page'">
      <div v-if="error" class="session-message">
        <v-alert type="error" variant="tonal" role="alert">{{ error }}</v-alert>
        <v-btn v-if="!user" class="mt-4" color="primary" @click="restoreSession">Повторить</v-btn>
      </div>
      <school v-if="user && !profileOpen" :token="token" @expired="clearSession" />
      <account-profile v-else-if="user" :profile="user" :token="token" @updated="user = $event" />
      <account-access v-else-if="!token" @signed-in="signIn" />
      <p v-else-if="busy" role="status">Загружаем профиль…</p>
    </v-main>
  </v-app>
</template>
