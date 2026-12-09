<template>
  <v-app>
    <v-main>
      <v-container style="max-width: 760px">
        <nav aria-label="Маршруты" class="mb-6">
          <v-btn variant="text" to="/hi">Первый компонент</v-btn>
          <v-btn variant="text" to="/warriors">Воины</v-btn>
        </nav>
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>
