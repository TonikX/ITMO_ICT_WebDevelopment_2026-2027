<template>
  <v-app>
    <v-app-bar color="indigo-darken-3" flat>
      <v-app-bar-title>Практика Vue.js</v-app-bar-title>
      <v-btn to="/hi" variant="text">Приветствие</v-btn>
      <v-btn to="/warriors" variant="text">Воины</v-btn>
    </v-app-bar>
    <v-main>
      <v-container class="py-8" style="max-width: 880px;">
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>
