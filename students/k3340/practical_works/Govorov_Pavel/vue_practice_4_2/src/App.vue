<script setup>
import { RouterLink, RouterView } from "vue-router";
</script>

<template>
  <main class="page">
    <header class="topbar">
      <div><strong>Vue · практика 4.2</strong><span>Компоненты и работа с API</span></div>
      <nav><RouterLink to="/hi">Первый компонент</RouterLink><RouterLink to="/animals">Животные</RouterLink></nav>
    </header>
    <RouterView />
  </main>
</template>
