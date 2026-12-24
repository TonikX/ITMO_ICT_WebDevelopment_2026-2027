<template>
  <v-app>
    <header>
      <v-container class="d-flex align-center flex-wrap ga-2">
        <router-link class="brand" to="/">Нева</router-link>
        <nav class="d-flex ga-1">
          <v-btn v-for="link in links" :key="link.path" :to="link.path" variant="text" color="primary">
            {{ link.title }}
          </v-btn>
        </nav>
        <v-spacer />
        <v-btn color="primary" :to="loggedIn ? '/profile' : '/login'">
          {{ loggedIn ? 'Личный кабинет' : 'Войти' }}
        </v-btn>
      </v-container>
    </header>
    <v-main>
      <v-container class="py-8">
        <router-view :key="$route.fullPath" />
      </v-container>
    </v-main>
  </v-app>
</template>

<script>
export default {
  data() {
    return {
      loggedIn: !!localStorage.getItem('token'),
      links: [
        { path: '/rooms', title: 'Номера' },
        { path: '/stays', title: 'Заселение' },
        { path: '/guests', title: 'Гости' },
        { path: '/reports', title: 'Отчёты' }
      ]
    }
  },
  watch: {
    $route() {
      this.loggedIn = !!localStorage.getItem('token')
    }
  }
}
</script>

<style>
.v-application { font-family: Arial, sans-serif }
.v-application .v-container { max-width: 1080px }
header { background: rgb(var(--v-theme-surface)); border-bottom: 1px solid #dce1f2 }
.brand, h1 { font: 38px Georgia, serif; color: inherit }
.brand { color: rgb(var(--v-theme-primary)); text-decoration: none; margin-right: 28px }
h1, h2, .v-alert { margin-bottom: 20px }
h2 { font-size: 20px }
.v-btn { text-transform: none; letter-spacing: normal }
.panel { max-width: 480px; margin: auto }
@media (max-width: 760px) {
  nav { order: 3; width: 100%; overflow: auto }
  nav .v-btn { padding: 0 8px; min-width: 0; flex-shrink: 0 }
}
</style>
