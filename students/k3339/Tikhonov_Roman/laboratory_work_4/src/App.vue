<template>
  <v-app>
    <v-app-bar v-if="authorized" color="primary" title="Биржа труда">
      <v-spacer />
      <v-btn variant="text" @click="logout">Выйти</v-btn>
    </v-app-bar>
    <v-navigation-drawer v-if="authorized">
      <v-list nav>
        <v-list-item to="/profile" title="Профиль" />
        <v-list-item to="/professions" title="Профессии" />
        <v-list-item to="/educations" title="Уровни образования" />
        <v-list-item to="/employers" title="Работодатели" />
        <v-list-item to="/vacancies" title="Вакансии" />
        <v-list-item to="/applicants" title="Соискатели" />
        <v-list-item to="/applications" title="Заявки" />
        <v-list-item to="/courses" title="Курсы" />
        <v-list-item to="/allowances" title="Пособия" />
        <v-list-item to="/reports" title="Отчёты" />
      </v-list>
    </v-navigation-drawer>
    <v-main>
      <router-view />
    </v-main>
  </v-app>
</template>

<script>
import auth from '@/api/auth'

export default {
  computed: {
    authorized() {
      const name = this.$route.name
      return name !== 'login' && name !== 'register'
    }
  },
  methods: {
    async logout() {
      try {
        await auth.logout()
      } catch (e) {
      }
      localStorage.removeItem('token')
      this.$router.push('/login')
    }
  }
}
</script>
