<script setup>
import { ref, computed, onMounted } from 'vue'
import { list, errorText } from '../api'
import { filterGames } from '../library'
import GameCard from '../components/GameCard.vue'

const games = ref([]), studios = ref([]), genres = ref([]), platforms = ref([])
const links = ref([]), releases = ref([])
const query = ref(''), genre = ref(null), platform = ref(null)
const loading = ref(true), error = ref('')
const filtered = computed(() => filterGames(games.value, links.value, releases.value,
  { query: query.value, genre: genre.value, platform: platform.value }))
const studioName = id => studios.value.find(s => s.id === id)?.name
const genreNames = id => links.value.filter(l => l.game === id).map(l => genres.value.find(g => g.id === l.genre)?.name).filter(Boolean)
const platformNames = id => releases.value.filter(l => l.game === id).map(l => platforms.value.find(p => p.id === l.platform)?.name).filter(Boolean)
async function load() {
  loading.value = true; error.value = ''
  try {
    const data = await Promise.all(['games','studios','genres','platforms','game-genres','game-platforms'].map(list))
    ;[games.value, studios.value, genres.value, platforms.value, links.value, releases.value] = data
  } catch (e) { error.value = errorText(e) }
  finally { loading.value = false }
}
onMounted(load)
</script>
<template>
  <div class="page-heading">
    <div><h1>Каталог видеоигр</h1><p class="subtitle">Находите игры по жанрам и платформам и собирайте собственную библиотеку.</p></div>
    <v-btn to="/library" color="primary" variant="tonal">Моя библиотека</v-btn>
  </div>
  <div class="panel mb-6">
    <div class="filters">
      <v-text-field v-model="query" label="Поиск по названию" clearable hide-details />
      <v-select v-model="genre" :items="genres" item-title="name" item-value="id" label="Жанр" clearable hide-details />
      <v-select v-model="platform" :items="platforms" item-title="name" item-value="id" label="Платформа" clearable hide-details />
    </div>
  </div>
  <v-progress-linear v-if="loading" indeterminate color="primary" />
  <v-alert v-else-if="error" type="error">{{ error }} <v-btn class="ml-2" variant="text" @click="load">Повторить</v-btn></v-alert>
  <template v-else>
    <p class="text-medium-emphasis mb-4">Найдено: {{ filtered.length }} из {{ games.length }}</p>
    <div v-if="filtered.length" class="grid">
      <GameCard v-for="game in filtered" :key="game.id" :game="game" :studio="studioName(game.studio)" :genres="genreNames(game.id)" :platforms="platformNames(game.id)" />
    </div>
    <div v-else class="panel">Игры не найдены. Измените поиск или фильтры.</div>
  </template>
</template>
