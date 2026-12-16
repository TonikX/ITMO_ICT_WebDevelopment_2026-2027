<template>
  <nav aria-label="Практика 4.2">
    <router-link to="/hi">Первый компонент</router-link>
    <router-link to="/warriors">Воины</router-link>
    <router-link to="/tutorial">Упражнения Vue</router-link>
  </nav>
  <main><router-view /></main>
</template>

<style>
body { max-width: 760px; margin: 24px auto; padding: 0 16px; font: 1rem/1.5 system-ui, sans-serif; }
nav { display: flex; flex-wrap: wrap; gap: 16px; }
.router-link-active { font-weight: bold; }
form { display: flex; align-items: end; gap: 10px; flex-wrap: wrap; }
label { display: grid; }
button, input, select { font: inherit; }
li { margin-block: 4px; }
</style>
