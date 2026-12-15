<template>
  <v-app>
    <v-app-bar color="primary" density="compact">
      <v-app-bar-title>Практика 4.2</v-app-bar-title>
      <v-btn to="/hi">Hello</v-btn>
      <v-btn to="/warriors">Воины</v-btn>
    </v-app-bar>
    <v-main>
      <router-view />
    </v-main>
  </v-app>
</template>
