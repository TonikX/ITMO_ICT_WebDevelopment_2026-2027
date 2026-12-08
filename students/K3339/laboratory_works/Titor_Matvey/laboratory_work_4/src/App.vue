<template>
  <v-app>
    <v-app-bar color="indigo-darken-3">
      <v-app-bar-title>Биржа труда</v-app-bar-title>
      <v-btn to="/">Главная</v-btn>
      <v-btn to="/vacancies">Вакансии</v-btn>
      <template v-if="logged">
        <v-btn to="/applicants">Соискатели</v-btn>
        <v-btn to="/matching">Подбор</v-btn>
        <v-btn to="/benefits">Пособия</v-btn>
        <v-btn to="/courses">Курсы</v-btn>
        <v-btn to="/reports">Отчёты</v-btn>
        <v-btn to="/profile">{{ username }}</v-btn>
        <v-btn @click="logout">Выйти</v-btn>
      </template>
      <template v-else>
        <v-btn to="/login">Войти</v-btn>
        <v-btn to="/register">Регистрация</v-btn>
      </template>
    </v-app-bar>
    <v-main>
      <v-container fluid>
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>

<script>
export default {
  data() {
    return { logged: false, username: '' }
  },
  watch: {
    '$route'() {
      this.refresh()
    },
  },
  created() {
    this.refresh()
  },
  methods: {
    refresh() {
      this.logged = !!localStorage.getItem('token')
      this.username = localStorage.getItem('username') || 'профиль'
    },
    logout() {
      localStorage.removeItem('token')
      localStorage.removeItem('username')
      this.refresh()
      this.$router.push({ name: 'login' })
    },
  },
}
</script>
