<template>
  <v-app>
    <v-app-bar color="deep-purple-darken-3">
      <v-app-bar-title>Vue.js · Практика 4.2</v-app-bar-title>
      <v-btn to="/hi" variant="text">Приветствие</v-btn>
      <v-btn to="/warriors" variant="text">Воины</v-btn>
    </v-app-bar>
    <v-main>
      <v-container class="py-8">
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>
