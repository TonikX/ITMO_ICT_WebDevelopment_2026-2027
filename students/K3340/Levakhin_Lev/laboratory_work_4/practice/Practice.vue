<template>
  <v-app>
    <main class="mx-auto pa-6 w-100" style="max-width: 760px">
      <nav class="d-flex ga-4 mb-8">
        <RouterLink to="/hi">Первый компонент</RouterLink>
        <RouterLink to="/warriors">Список участников</RouterLink>
      </nav>
      <RouterView />
    </main>
  </v-app>
</template>
