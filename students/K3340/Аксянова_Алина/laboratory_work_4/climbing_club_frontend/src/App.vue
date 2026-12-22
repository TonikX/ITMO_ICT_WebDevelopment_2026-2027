<template>
  <v-app>
    <v-app-bar color="primary">
      <v-app-bar-title>
        <v-icon class="mr-2">mdi-image-filter-hdr</v-icon>
        Альпинистский клуб
      </v-app-bar-title>

      <v-btn to="/">
        Главная
      </v-btn>

      <template v-if="user?.is_staff">
        <v-menu>
          <template v-slot:activator="{ props }">
            <v-btn
              v-bind="props"
              append-icon="mdi-chevron-down"
            >
              Горы и маршруты
            </v-btn>
          </template>

          <v-list>
            <v-list-item to="/mountains">
              <v-list-item-title>Горы</v-list-item-title>
            </v-list-item>

            <v-list-item to="/routes">
              <v-list-item-title>Маршруты</v-list-item-title>
            </v-list-item>
          </v-list>
        </v-menu>

        <v-menu>
          <template v-slot:activator="{ props }">
            <v-btn
              v-bind="props"
              append-icon="mdi-chevron-down"
            >
              Участники
            </v-btn>
          </template>

          <v-list>
            <v-list-item to="/clubs">
              <v-list-item-title>Клубы</v-list-item-title>
            </v-list-item>

            <v-list-item to="/climbers">
              <v-list-item-title>Альпинисты</v-list-item-title>
            </v-list-item>

            <v-list-item to="/teams">
              <v-list-item-title>Группы</v-list-item-title>
            </v-list-item>
          </v-list>
        </v-menu>

        <v-menu>
          <template v-slot:activator="{ props }">
            <v-btn
              v-bind="props"
              append-icon="mdi-chevron-down"
            >
              Восхождения
            </v-btn>
          </template>

          <v-list>
            <v-list-item to="/ascents">
              <v-list-item-title>
                Список восхождений
              </v-list-item-title>
            </v-list-item>

            <v-list-item to="/incidents">
              <v-list-item-title>
                Происшествия
              </v-list-item-title>
            </v-list-item>
          </v-list>
        </v-menu>

        <v-menu>
          <template v-slot:activator="{ props }">
            <v-btn
              v-bind="props"
              append-icon="mdi-chevron-down"
            >
              Статистика
            </v-btn>
          </template>

          <v-list>
            <v-list-item to="/analytics">
              <v-list-item-title>
                Аналитика
              </v-list-item-title>
            </v-list-item>

            <v-list-item to="/reports">
              <v-list-item-title>
                Отчёты
              </v-list-item-title>
            </v-list-item>
          </v-list>
        </v-menu>
      </template>

      <template v-if="token">
        <v-btn to="/profile">
          <v-icon class="mr-2">mdi-account</v-icon>
          {{ user?.username || 'Личный кабинет' }}
        </v-btn>

        <v-btn @click="logout" class="mr-4">
          Выйти
        </v-btn>
      </template>

      <template v-else>
        <v-btn to="/login">
          Войти
        </v-btn>

        <v-btn to="/register" class="mr-4">
          Регистрация
        </v-btn>
      </template>
    </v-app-bar>

    <v-main>
      <v-container>
        <v-alert v-if="error" type="error" class="mb-4">
          {{ error }}
        </v-alert>

        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>

<script>
import api, { token, user, removeToken } from './api'

export default {
  name: 'App',

  setup() {
    return { token, user }
  },

  data() {
    return {
      error: ''
    }
  },

  methods: {
    async logout() {
      this.error = ''

      try {
        await api.post('auth/token/logout/')
        removeToken()
        this.$router.push('/login')
      } catch (error) {
        if (error.response?.status === 401) {
          removeToken()
          this.$router.push('/login')
        } else {
          this.error = 'Не удалось выйти из системы'
        }
      }
    }
  }
}
</script>