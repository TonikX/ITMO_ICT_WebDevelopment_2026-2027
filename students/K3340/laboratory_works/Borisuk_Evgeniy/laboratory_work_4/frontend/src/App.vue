<script setup>
import { useRouter } from "vue-router";
import { request, session } from "./api";
const router = useRouter();
async function logout() {
  try {
    await request("/auth/token/logout/", { method: "POST" });
  } catch {
    alert("Сервер не подтвердил выход. Локальная сессия завершена.");
  } finally {
    session.token = "";
    session.user = null;
    router.push("/tables");
  }
}
</script>
<template>
  <v-app>
    <v-app-bar color="green-darken-4">
      <v-app-bar-title>Бильярдный клуб</v-app-bar-title>
      <v-btn to="/tables">Столы</v-btn>
      <template v-if="session.user">
        <v-btn :to="session.user.is_staff ? '/admin/bookings' : '/bookings'">
          Брони
        </v-btn>
        <v-btn to="/profile">Профиль</v-btn>
        <v-btn @click="logout">Выйти</v-btn>
      </template>
      <template v-else>
        <v-btn :to="{ path: '/login', query: { next: $route.query.next } }">
          Войти
        </v-btn>
        <v-btn :to="{ path: '/register', query: { next: $route.query.next } }">
          Регистрация
        </v-btn>
      </template>
    </v-app-bar>
    <v-main>
      <v-container>
        <nav v-if="session.user?.is_staff" class="mb-4">
          <v-btn variant="text" to="/admin/bookings">Брони</v-btn>
          <v-btn variant="text" to="/admin/catalog">Каталог</v-btn>
          <v-btn variant="text" to="/admin/tariffs">Тарифы</v-btn>
          <v-btn variant="text" to="/admin/opening-hours">Расписание</v-btn>
          <v-btn variant="text" to="/admin/reports">Отчёты</v-btn>
        </nav>
        <router-view :key="$route.fullPath" />
      </v-container>
    </v-main>
  </v-app>
</template>
<style>
.v-main .v-container {
  max-width: 1120px;
  padding-top: clamp(24px, 5vw, 68px);
  padding-bottom: 64px;
}
h1 {
  font:
    500 clamp(30px, 5vw, 52px)/1.15 Georgia,
    serif;
  color: #143b32;
  letter-spacing: -0.03em;
  margin-bottom: 28px;
}
.v-main .v-card {
  border: 1px solid #d5e0dc;
  border-radius: 16px;
  box-shadow: none;
  padding: 10px;
}
.v-main .v-form {
  max-width: 580px;
  background: white;
  padding: 24px;
  border: 1px solid #d5e0dc;
  border-radius: 16px;
}
.v-main .v-btn {
  text-transform: none;
  letter-spacing: 0;
  font-weight: 600;
}
.v-main .v-btn[type="submit"],
.v-card-actions a {
  background: #175c49;
  color: white;
}
.v-main .v-alert {
  margin-bottom: 20px;
  white-space: pre-line;
}
.v-main nav {
  display: flex;
  flex-wrap: wrap;
}
.v-main h2,
.v-main p {
  margin: 16px 0;
}
.v-app-bar .v-btn {
  text-transform: none;
  letter-spacing: 0;
}
@media (max-width: 640px) {
  .v-app-bar-title {
    display: none;
  }
  .v-app-bar .v-btn {
    min-width: 0;
    padding: 0 7px;
    font-size: 13px;
  }
  .v-main .v-form {
    padding: 14px;
  }
  .v-card-actions {
    flex-wrap: wrap;
  }
  .v-toolbar__content {
    justify-content: center;
  }
}
</style>
