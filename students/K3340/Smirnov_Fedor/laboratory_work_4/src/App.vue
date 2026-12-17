<template>
  <v-app>
    <v-app-bar color="primary" elevation="2">
      <v-container class="d-flex align-center px-2 px-sm-4">
        <span class="text-h6 mr-2 mr-sm-4">Автопарк</span>
        <template v-if="user?.is_staff">
          <v-menu v-if="$vuetify.display.smAndDown">
            <template #activator="{ props }">
              <v-btn v-bind="props">Разделы ▾</v-btn>
            </template>
            <v-list>
              <v-list-item v-for="(label, path) in sections" :key="path" :to="path" :title="label" />
            </v-list>
          </v-menu>
          <template v-else>
            <v-btn v-for="(label, path) in sections" :key="path" :to="path">{{ label }}</v-btn>
          </template>
        </template>
        <v-spacer />
        <template v-if="user">
          <v-btn to="/profile">Профиль</v-btn>
          <v-btn @click="logout">Выйти</v-btn>
        </template>
      </v-container>
    </v-app-bar>

    <v-main>
      <v-container class="py-8">
        <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
        <router-view v-if="$route.meta.public" :key="$route.path" @login="loadUser" />
        <router-view v-else-if="user && $route.path === '/profile'" :user="user" @updated="loadUser" />
        <router-view v-else-if="user?.is_staff" />
        <p v-else-if="user">Доступен только <router-link to="/profile">профиль</router-link>.</p>
        <v-progress-linear v-else-if="!error" indeterminate color="primary" aria-label="Загрузка профиля" />
        <v-btn v-else @click="loadUser">Повторить</v-btn>
      </v-container>
    </v-main>
  </v-app>
</template>

<script>
import { api, errorMessage } from '@/api'

export default {
  data() {
    return {
      user: null, error: '',
      sections: {
        '/shifts': 'График смен', '/drivers': 'Водители', '/buses': 'Автобусы',
        '/routes': 'Маршруты', '/references': 'Справки', '/report': 'Отчёт'
      }
    }
  },
  mounted() {
    if (sessionStorage.getItem('fleetToken')) this.loadUser()
  },
  methods: {
    async loadUser() {
      this.error = ''
      try {
        this.user = (await api.get('/auth/users/me/')).data
        if (!this.user.is_staff) this.$router.replace('/profile')
      } catch (error) {
        this.error = errorMessage(error)
      }
    },
    async logout() {
      try {
        await api.post('/auth/token/logout/')
        sessionStorage.removeItem('fleetToken')
        this.user = null
        this.error = ''
        this.$router.replace('/login')
      } catch (error) {
        this.error = errorMessage(error)
      }
    }
  }
}
</script>
