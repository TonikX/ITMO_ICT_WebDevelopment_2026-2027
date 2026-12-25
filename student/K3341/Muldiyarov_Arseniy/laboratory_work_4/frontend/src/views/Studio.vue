<script setup>
import { ref, onMounted } from 'vue'
import { api, errorText } from '../api'
import GameCard from '../components/GameCard.vue'
const props = defineProps({ id: String })
const studio = ref(null), error = ref(''), loading = ref(true)
onMounted(async () => {
  try { studio.value = (await api.get(`/api/studios/${props.id}/games/`)).data }
  catch (e) { error.value = errorText(e) } finally { loading.value = false }
})
</script>
<template>
  <v-btn variant="text" to="/" class="mb-5">← Каталог</v-btn>
  <v-progress-linear v-if="loading" indeterminate color="primary" />
  <v-alert v-else-if="error" type="error">{{ error }}</v-alert>
  <template v-else-if="studio">
    <div class="page-heading"><div><h1>{{ studio.name }}</h1><p class="subtitle">Страна: {{ studio.country }} · Игр: {{ studio.games.length }}</p></div></div>
    <div v-if="studio.games.length" class="grid"><GameCard v-for="game in studio.games" :key="game.id" :game="game" :studio="studio.name" /></div>
    <p v-else class="panel">В каталоге пока нет игр этой студии.</p>
  </template>
</template>
