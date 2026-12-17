<template>
  <div class="app">
    <nav>
      <router-link to="/hi">Hello</router-link>
      <router-link to="/warriors">Воины</router-link>
    </nav>
    <router-view />
  </div>
</template>

<style>
.app {
  max-width: 900px;
  margin: 0 auto;
  padding: 16px;
}
nav {
  display: flex;
  gap: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #ddd;
}
</style>
