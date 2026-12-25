<script setup>
defineProps({ game: Object, studio: String, genres: Array, platforms: Array })
</script>
<template>
  <v-card class="game-card d-flex flex-column">
    <div class="game-accent"></div>
    <v-card-title class="pt-5">{{ game.title }}</v-card-title>
    <v-card-subtitle>{{ studio || 'Студия не указана' }}</v-card-subtitle>
    <v-card-text class="flex-grow-1">
      <p class="clamp mb-4">{{ game.description }}</p>
      <div v-if="genres?.length" class="chips mb-3">
        <v-chip v-for="name in genres" :key="name" size="small" color="secondary" variant="tonal">{{ name }}</v-chip>
      </div>
      <p v-if="platforms?.length" class="text-caption text-medium-emphasis">{{ platforms.join(' · ') }}</p>
    </v-card-text>
    <v-card-actions class="pa-4 pt-0">
      <v-btn :to="{ name:'game', params:{id:game.id} }" color="primary" variant="tonal" block>Подробнее</v-btn>
    </v-card-actions>
  </v-card>
</template>
