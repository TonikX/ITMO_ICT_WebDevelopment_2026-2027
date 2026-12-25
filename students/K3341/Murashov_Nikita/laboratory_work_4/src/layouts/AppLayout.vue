<template>
  <v-navigation-drawer
    v-model="drawer"
    mobile-breakpoint="md"
    color="primary"
    theme="dark"
    width="256"
  >
    <div class="pa-4 d-flex align-center ga-3">
      <v-avatar color="accent" size="40" rounded="lg">
        <v-icon icon="mdi-library" color="white" />
      </v-avatar>
      <div>
        <div class="text-subtitle-1 font-weight-bold lh-sm">ИС Библиотека</div>
        <div class="text-caption text-medium-emphasis">Учёт фонда и выдач</div>
      </div>
    </div>

    <v-divider class="mx-3 mb-2 border-opacity-25" />

    <v-list nav density="comfortable" class="px-2">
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
        <v-divider class="mb-3 border-opacity-25" />
        <v-btn
          block
          variant="tonal"
          color="white"
          prepend-icon="mdi-logout"
          @click="handleLogout"
        >
          Выйти
        </v-btn>
      </div>
    </template>
  </v-navigation-drawer>

  <v-app-bar color="surface" elevation="1" height="64">
    <v-app-bar-nav-icon @click="drawer = !drawer" />

    <v-app-bar-title class="font-weight-bold text-primary">
      ИС Библиотека
    </v-app-bar-title>

    <v-spacer />

    <div class="d-flex align-center ga-3 pr-3">
      <v-btn
        variant="text"
        color="primary"
        to="/profile"
        prepend-icon="mdi-account-circle-outline"
        class="text-none"
      >
        <span class="d-none d-sm-inline">{{ auth.fullName }}</span>
      </v-btn>

      <v-chip
        :color="auth.isLibrarian ? 'accent' : 'secondary'"
        variant="flat"
        size="small"
        class="font-weight-medium"
      >
        <v-icon
          start
          size="16"
          :icon="auth.isLibrarian ? 'mdi-shield-account' : 'mdi-book-account'"
        />
        {{ auth.isLibrarian ? 'Библиотекарь' : 'Читатель' }}
      </v-chip>

      <v-btn
        variant="outlined"
        color="primary"
        size="small"
        prepend-icon="mdi-logout"
        @click="handleLogout"
      >
        <span class="d-none d-md-inline">Выйти</span>
      </v-btn>
    </div>
  </v-app-bar>

  <v-main class="bg-background">
    <v-container fluid class="pa-4 pa-md-6">
      <router-view />
    </v-container>
  </v-main>
</template>

<script setup>
/**
 * Основной макет авторизованной зоны: боковая навигация с учётом роли пользователя,
 * верхняя панель с ФИО/ролью и кнопка выхода из системы.
 */
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useDisplay } from 'vuetify'
import { useAuthStore } from '../stores/auth'
import { useNotifyStore } from '../stores/notify'

const router = useRouter()
const auth = useAuthStore()
const notify = useNotifyStore()
const { mdAndUp } = useDisplay()

const drawer = ref(mdAndUp.value)

// Пункты меню «Читатели» и «Отчёты» доступны только библиотекарю
const navItems = computed(() => {
  const items = [
    { title: 'Книги', to: '/books', icon: 'mdi-book-open-page-variant' },
    { title: 'Читальные залы', to: '/halls', icon: 'mdi-domain' },
  ]

  if (auth.isLibrarian) {
    items.push({ title: 'Читатели', to: '/readers', icon: 'mdi-account-group' })
  }

  items.push({
    title: 'Выдача и возврат',
    to: '/loans',
    icon: 'mdi-swap-horizontal-bold',
  })

  if (auth.isLibrarian) {
    items.push({ title: 'Отчёты', to: '/reports', icon: 'mdi-chart-bar' })
  }

  items.push({
    title: 'Личный кабинет',
    to: '/profile',
    icon: 'mdi-account-cog',
  })

  return items
})

async function handleLogout() {
  await auth.logout()
  notify.show('Вы вышли из системы.', 'info')
  router.push({ name: 'login' })
}
</script>
