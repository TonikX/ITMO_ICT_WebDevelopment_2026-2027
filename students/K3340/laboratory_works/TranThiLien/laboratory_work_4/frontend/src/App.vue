<template>
  <v-app>
    <template v-if="auth.isAuthenticated">
      <v-navigation-drawer v-model="drawer" color="primary" width="264">
        <div class="pa-4 d-flex align-center ga-3">
          <v-icon size="32">mdi-bookshelf</v-icon>
          <div>
            <div class="text-subtitle-1 font-weight-bold">Библиотека</div>
            <div class="text-caption" style="opacity: .8">рабочее место библиотекаря</div>
          </div>
        </div>
        <v-divider class="mb-2" style="opacity: .3" />
        <v-list nav density="compact">
          <template v-for="group in menu" :key="group.title">
            <v-list-subheader class="text-white" style="opacity: .7">{{ group.title }}</v-list-subheader>
            <v-list-item
              v-for="item in group.items"
              :key="item.to"
              :to="item.to"
              :prepend-icon="item.icon"
              :title="item.title"
              :exact="item.to === '/'"
            />
          </template>
        </v-list>
      </v-navigation-drawer>

      <v-app-bar flat border="b" color="surface">
        <v-app-bar-nav-icon @click="drawer = !drawer" />
        <v-app-bar-title>{{ route.meta.title }}</v-app-bar-title>
        <v-menu>
          <template #activator="{ props }">
            <v-btn v-bind="props" variant="text" prepend-icon="mdi-account-circle" class="text-none">
              {{ auth.displayName }}
            </v-btn>
          </template>
          <v-list density="compact">
            <v-list-item to="/profile" prepend-icon="mdi-account-edit" title="Профиль" />
            <v-list-item prepend-icon="mdi-logout" title="Выйти" @click="logout" />
          </v-list>
        </v-menu>
      </v-app-bar>
    </template>

    <v-main>
      <router-view />
    </v-main>

    <v-snackbar v-model="notify.show" :color="notify.color" timeout="4000" location="bottom right">
      {{ notify.text }}
      <template #actions>
        <v-btn icon="mdi-close" variant="text" @click="notify.show = false" />
      </template>
    </v-snackbar>
  </v-app>
</template>

<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNotifyStore } from '@/stores/notify'

const auth = useAuthStore()
const notify = useNotifyStore()
const route = useRoute()
const router = useRouter()
const drawer = ref(true)

const menu = [
  {
    title: 'Работа с фондом',
    items: [
      { to: '/', title: 'Главная', icon: 'mdi-view-dashboard-outline' },
      { to: '/readers', title: 'Читатели', icon: 'mdi-account-group-outline' },
      { to: '/loans', title: 'Выдачи', icon: 'mdi-book-arrow-right-outline' },
      { to: '/books', title: 'Книги', icon: 'mdi-book-open-page-variant-outline' },
      { to: '/copies', title: 'Экземпляры', icon: 'mdi-barcode' },
      { to: '/readers/expired', title: 'Перерегистрация', icon: 'mdi-account-clock-outline' },
    ],
  },
  {
    title: 'Справочники',
    items: [
      { to: '/rooms', title: 'Читальные залы', icon: 'mdi-door-open' },
      { to: '/sections', title: 'Разделы', icon: 'mdi-shape-outline' },
      { to: '/publishers', title: 'Издательства', icon: 'mdi-domain' },
      { to: '/authors', title: 'Авторы', icon: 'mdi-feather' },
    ],
  },
  {
    title: 'Отчётность',
    items: [
      { to: '/analytics', title: 'Аналитика', icon: 'mdi-chart-box-outline' },
      { to: '/report', title: 'Отчёт за месяц', icon: 'mdi-calendar-month-outline' },
    ],
  },
]

async function logout() {
  await auth.logout()
  router.push({ name: 'login' })
}
</script>
