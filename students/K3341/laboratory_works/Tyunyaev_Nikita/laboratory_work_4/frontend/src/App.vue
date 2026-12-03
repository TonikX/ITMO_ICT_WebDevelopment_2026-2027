<template>
  <v-app>
    <v-navigation-drawer v-model="drawer" app color="primary" theme="dark" width="260">
      <div class="pa-4 d-flex align-center ga-3">
        <v-avatar color="white" size="40">
          <v-icon color="primary" icon="mdi-airplane-takeoff" size="24" />
        </v-avatar>
        <div>
          <div class="text-subtitle-1 font-weight-bold">АИС «Аэропорт»</div>
          <div class="text-caption text-blue-lighten-4">Вариант 14 · K3341</div>
        </div>
      </div>

      <v-divider class="border-opacity-25" />

      <v-list nav density="comfortable" class="mt-2">
        <v-list-item
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          :prepend-icon="item.icon"
          :title="item.title"
          rounded="lg"
          class="mb-1"
        />
      </v-list>

      <template #append>
        <div class="pa-3">
          <v-card v-if="auth.isAuthenticated" variant="tonal" color="white" class="pa-3">
            <div class="text-body-2 font-weight-bold">
              {{ auth.user?.username || 'Пользователь' }}
            </div>
            <div class="text-caption text-blue-lighten-4 mb-2">
              {{ auth.user?.department || 'Аэропорт' }}
            </div>
            <v-btn
              block
              size="small"
              variant="outlined"
              prepend-icon="mdi-account-cog"
              to="/profile"
              class="mb-2"
            >
              Профиль
            </v-btn>
            <v-btn
              block
              size="small"
              color="red-lighten-2"
              variant="flat"
              prepend-icon="mdi-logout"
              @click="handleLogout"
            >
              Выйти
            </v-btn>
          </v-card>

          <div v-else class="d-flex flex-column ga-2">
            <v-btn block color="white" variant="flat" to="/login" prepend-icon="mdi-login">
              Войти
            </v-btn>
            <v-btn block color="white" variant="outlined" to="/register" prepend-icon="mdi-account-plus">
              Регистрация
            </v-btn>
          </div>
        </div>
      </template>
    </v-navigation-drawer>

    <v-app-bar app flat border color="surface">
      <v-app-bar-nav-icon @click="drawer = !drawer" />
      <v-toolbar-title class="font-weight-medium">
        {{ route.meta?.title || 'Информационная система аэропорта' }}
      </v-toolbar-title>
      <v-spacer />
      <v-chip
        v-if="auth.isAuthenticated"
        color="success"
        variant="tonal"
        prepend-icon="mdi-shield-check"
        class="mr-3"
        to="/profile"
      >
        {{ auth.user?.username }}
      </v-chip>
      <v-chip
        v-else
        color="warning"
        variant="tonal"
        prepend-icon="mdi-eye-outline"
        class="mr-3"
        to="/login"
      >
        Гостевой просмотр (войдите для редактирования)
      </v-chip>
    </v-app-bar>

    <v-main class="bg-background">
      <v-container fluid class="pa-6">
        <router-view />
      </v-container>
    </v-main>

    <v-snackbar v-model="snackbar.show" :color="snackbar.color" :timeout="3500" location="bottom right">
      {{ snackbar.text }}
      <template #actions>
        <v-btn variant="text" @click="snackbar.show = false">Закрыть</v-btn>
      </template>
    </v-snackbar>
  </v-app>
</template>

<script setup>
import { provide, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const drawer = ref(true)
const snackbar = reactive({
  show: false,
  text: '',
  color: 'success'
})

function notify(text, color = 'success') {
  snackbar.text = text
  snackbar.color = color
  snackbar.show = true
}
provide('notify', notify)

const navItems = [
  { title: 'Аналитика и отчёт', to: '/', icon: 'mdi-chart-box-outline' },
  { title: 'Рейсы и посадки', to: '/flights', icon: 'mdi-airplane-clock' },
  { title: 'Парк самолётов', to: '/fleet', icon: 'mdi-airplane' },
  { title: 'Персонал (кадры)', to: '/employees', icon: 'mdi-account-group' },
  { title: 'Маршруты и экипажи', to: '/routes-crews', icon: 'mdi-map-marker-path' }
]

async function handleLogout() {
  await auth.logout()
  notify('Вы вышли из системы', 'info')
  router.push('/login')
}
</script>
