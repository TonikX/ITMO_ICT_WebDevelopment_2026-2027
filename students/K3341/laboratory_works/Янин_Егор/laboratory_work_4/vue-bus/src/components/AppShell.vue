<template>
  <v-app-bar color="primary">
    <v-app-bar-nav-icon
      class="d-md-none"
      aria-label="Открыть меню"
      @click="drawerOpen = !drawerOpen"
    />
    <v-toolbar-title>Автопарк</v-toolbar-title>
    <div class="d-none d-md-flex">
      <v-btn
        v-for="item in navigationItems"
        :key="item.name"
        :to="{ name: item.name }"
        variant="text"
      >
        {{ item.label }}
      </v-btn>
    </div>
    <v-spacer />
    <v-btn variant="text" @click="logout">Выйти</v-btn>
  </v-app-bar>
  <v-navigation-drawer v-model="drawerOpen" temporary>
    <v-list>
      <v-list-item
        v-for="item in navigationItems"
        :key="item.name"
        :to="{ name: item.name }"
        @click="drawerOpen = false"
      >
        {{ item.label }}
      </v-list-item>
    </v-list>
  </v-navigation-drawer>
  <v-main>
    <router-view />
  </v-main>
</template>

<script>
export default {
  name: 'AppShell',
  data() {
    return {
      drawerOpen: false,
      navigationItems: [
        { name: 'Home', label: 'Главная' },
        { name: 'DriverManagment', label: 'Водители' },
        { name: 'Buses', label: 'Автобусы' },
        { name: 'Routes', label: 'Маршруты' },
        { name: 'Schedules', label: 'Расписания' },
        { name: 'Departures', label: 'Выходы' },
        { name: 'Reports', label: 'Отчеты' },
        { name: 'Profile', label: 'Личный кабинет' },
      ],
    }
  },
  methods: {
    logout() {
      localStorage.removeItem('access')
      localStorage.removeItem('refresh')
      this.$router.replace({ name: 'AuthView' })
    },
  },
}
</script>
