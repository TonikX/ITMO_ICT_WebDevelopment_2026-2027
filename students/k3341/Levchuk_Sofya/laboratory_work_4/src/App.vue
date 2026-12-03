<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { auth, logout } from './auth'
import { errorText } from './api'

const route = useRoute()
const router = useRouter()
const drawer = ref(null)
const error = ref('')
const leaving = ref(false)
const menu = [
  { title: 'Договоры', to: '/contracts', icon: 'mdi-file-document-outline' },
  { title: 'Страховые случаи', to: '/insurance-cases', icon: 'mdi-clipboard-text-outline' },
  { title: 'Клиенты', to: '/clients', icon: 'mdi-account-group-outline' },
  { title: 'Агенты', to: '/agents', icon: 'mdi-account-tie-outline' },
  { title: 'Отчеты', to: '/reports', icon: 'mdi-chart-box-outline' },
  { title: 'Учетная запись', to: '/profile', icon: 'mdi-account-circle-outline' },
]

async function leave() {
  leaving.value = true
  error.value = ''
  try {
    await logout()
    await router.push('/login')
  } catch (err) {
    error.value = errorText(err)
  } finally {
    leaving.value = false
  }
}
</script>

<template>
  <v-app>
    <template v-if="!route.meta.public">
      <v-navigation-drawer v-model="drawer" width="246">
        <div class="brand">
          <v-icon icon="mdi-shield-check-outline" color="primary" size="30" />
          Страховая фирма
        </div>
        <v-divider />
        <v-list nav class="pa-3">
          <v-list-item
            v-for="item in menu"
            :key="item.to"
            :to="item.to"
            :title="item.title"
            :prepend-icon="item.icon"
            color="primary"
            rounded="lg"
          />
        </v-list>
      </v-navigation-drawer>
      <v-app-bar flat border height="64">
        <v-app-bar-nav-icon aria-label="Открыть меню" @click="drawer = !drawer" />
        <v-app-bar-title class="text-body-1">
          Управление страхованием
        </v-app-bar-title>
        <v-btn to="/profile" variant="text" prepend-icon="mdi-account-outline">
          {{ auth.user?.username || 'Профиль' }}
        </v-btn>
        <v-btn class="mr-3" :loading="leaving" @click="leave">
          Выйти
        </v-btn>
      </v-app-bar>
    </template>
    <v-main>
      <v-container class="page-container">
        <v-alert v-if="error" type="error" class="mb-4" closable @click:close="error = ''">
          {{ error }}
        </v-alert>
        <router-view :key="route.path" />
      </v-container>
    </v-main>
  </v-app>
</template>
