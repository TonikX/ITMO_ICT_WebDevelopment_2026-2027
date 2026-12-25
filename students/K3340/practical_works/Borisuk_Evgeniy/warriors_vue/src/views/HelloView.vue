<template>
  <v-card class="mx-auto" max-width="720" variant="outlined">
    <v-card-title class="text-h4">Привет, Vue.js!</v-card-title>
    <v-card-text class="text-body-1">
      Это отдельное представление, доступное по маршруту <code>/hi</code>.
      Перейдите к форме воинов, чтобы проверить работу компонентов и HTTP-запросов.
    </v-card-text>
    <v-card-actions><v-btn color="deep-purple" to="/warriors">Открыть список воинов</v-btn></v-card-actions>
  </v-card>
</template>
