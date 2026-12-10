<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'

const auth = useAuthStore()
const router = useRouter()

const drawer = ref(true)

async function logout() {
  try {
    await auth.logout()
  } catch (e) {
    console.warn('Ошибка завершения сессии на сервере', e)
  } finally {
    router.push('/login')
  }
}
</script>

<template>
  <v-app>
    <template v-if="auth.isAuthenticated">
      <v-app-bar color="primary">
        <v-app-bar-nav-icon
          @click="drawer = !drawer"
        />

        <v-app-bar-title>
          Библиотека
        </v-app-bar-title>

        <v-btn @click="logout">
          <v-icon start>mdi-logout</v-icon>
          Выйти
        </v-btn>
      </v-app-bar>

      <v-navigation-drawer v-model="drawer">
        <v-list nav>
          <v-list-item
            title="Главная"
            prepend-icon="mdi-home"
            to="/"
          />

          <v-list-item
            title="Личный кабинет"
            prepend-icon="mdi-account"
            to="/profile"
          />

          <v-list-item
            title="Каталог библиотеки"
            prepend-icon="mdi-bookshelf"
            to="/catalog"
          />

          <v-list-item
            title="Читальные залы"
            prepend-icon="mdi-door-open"
            to="/rooms"
          />

          <v-list-item
            title="Читатели"
            prepend-icon="mdi-account-group"
            to="/readers"
          />

          <v-list-item
            title="Экземпляры книг"
            prepend-icon="mdi-book-multiple"
            to="/copies"
          />

          <v-list-item
            title="Выдача и возврат"
            prepend-icon="mdi-swap-horizontal"
            to="/loans"
          />

          <v-list-item
            title="Аналитика"
            prepend-icon="mdi-chart-bar"
            to="/analytics"
          />

          <v-list-item
            title="Месячные отчёты"
            prepend-icon="mdi-file-chart"
            to="/reports"
          />
        </v-list>
      </v-navigation-drawer>
    </template>

    <v-main>
      <router-view />
    </v-main>
  </v-app>
</template>
