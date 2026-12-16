<script setup>
import { computed } from "vue";
import { useAuthStore } from "@/stores/auth";
import { useThemeStore } from "@/stores/theme";

const auth = useAuthStore();
const theme = useThemeStore();

const navLinks = computed(() => {
  if (!auth.isAuthenticated) {
    return [
      { to: "/login", label: "Вход" },
      { to: "/register", label: "Регистрация" },
    ];
  }
  if (auth.isOperator) {
    return [
      { to: "/operator", label: "Цех" },
      { to: "/operator/catalog", label: "Принтеры и материалы" },
      { to: "/operator/reports", label: "Отчёты" },
    ];
  }
  return [
    { to: "/orders", label: "Мои заказы" },
    { to: "/models", label: "3D-модели" },
  ];
});
</script>

<template>
  <header class="studio-header">
    <div class="wrap line">
      <RouterLink :to="auth.isAuthenticated ? auth.homeRoute : '/login'" aria-label="PrintStudio">
        <svg
          class="mark"
          viewBox="1 1 14 14"
          shape-rendering="crispEdges"
          role="img"
          aria-label="PrintStudio"
        >
          <path
            fill="currentColor"
            d="M1 1h14v1H1zM1 14h14v1H1zM1 2h1v12H1zM14 2h1v12h-1zM2 2h11v1H2zM2 3h10v1H2zM2 4h11v1H2zM2 5h8v1H2zm11 0h1v1h-1zM2 6h7v1H2zm8 0h1v1h-1zm2 0h1v1h-1zM2 7h6v1H2zm9 0h1v1h-1zM2 8h7v1H2zm8 0h1v1h-1zm2 0h1v1h-1zM2 9h4v1H2zm7 0h1v1H9zm4 0h1v1h-1zM2 10h3v1H2zm4 0h1v1H6zm2 0h1v1H8zm2 0h1v1h-1zm2 0h1v1h-1zM2 11h2v1H2zm5 0h1v1H7zm4 0h1v1h-1zM2 12h3v1H2zm4 0h1v1H6zm2 0h1v1H8zm2 0h1v1h-1zm2 0h1v1h-1zM5 13h1v1H5zm4 0h1v1H9zm4 0h1v1h-1z"
          />
        </svg>
      </RouterLink>

      <nav aria-label="Основная навигация">
        <RouterLink v-for="link in navLinks" :key="link.to" :to="link.to">
          {{ link.label }}
        </RouterLink>
      </nav>

      <button
        type="button"
        class="theme-btn"
        :title="theme.isLight ? 'Тёмная тема' : 'Светлая тема'"
        :aria-label="theme.isLight ? 'Тёмная тема' : 'Светлая тема'"
        @click="theme.toggle()"
      >
        <svg class="studio-icon" viewBox="0 0 24 24">
          <path v-if="theme.isLight" d="M21 14A9 9 0 0 1 10 3a9 9 0 1 0 11 11Z" />
          <template v-else>
            <circle cx="12" cy="12" r="4" />
            <path d="M12 1v4m0 14v4M1 12h4m14 0h4M4 4l3 3m10 10 3 3M4 20l3-3M17 7l3-3" />
          </template>
        </svg>
      </button>

      <RouterLink
        v-if="auth.isAuthenticated"
        to="/profile"
        class="profile-link"
        :title="`Профиль: ${auth.displayName}`"
        aria-label="Профиль"
      >
        <svg class="studio-icon profile-mobile-icon" viewBox="0 0 24 24" aria-hidden="true">
          <circle cx="12" cy="8" r="4" />
          <path d="M4 20c0-4 3.6-6 8-6s8 2 8 6" />
        </svg>
        <span class="profile-meta">
          <span>{{ auth.displayName }}</span>
          <small>{{ auth.isOperator ? "Оператор" : "Клиент" }}</small>
        </span>
      </RouterLink>
    </div>
  </header>
</template>
