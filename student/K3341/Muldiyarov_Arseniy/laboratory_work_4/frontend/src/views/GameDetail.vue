<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { api, errorText } from '../api'
import { auth } from '../auth'
const props = defineProps({ id: String })
const router = useRouter(), route = useRoute()
const game = ref(null), loading = ref(true), error = ref(''), saved = ref(''), busy = ref(null)
async function load() {
  loading.value = true; error.value = ''
  try { game.value = (await api.get(`/api/games/${props.id}/details/`)).data }
  catch(e) { error.value = errorText(e) } finally { loading.value = false }
}
async function add(release) {
  if (!auth.user) { router.push({ name:'login', query:{ next:route.fullPath } }); return }
  busy.value = release.id; error.value = ''; saved.value = ''
  try {
    await api.post('/api/library/', { game_platform: release.id, status:'planned', minutes:0 })
    saved.value = `Добавлена версия для ${release.platform.name}.`
  } catch(e) { error.value = errorText(e) }
  finally { busy.value = null }
}
onMounted(load)
</script>
<template>
  <v-btn variant="text" to="/" class="mb-5">← Каталог</v-btn>
  <v-progress-linear v-if="loading" indeterminate color="primary" />
  <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
  <v-alert v-if="saved" type="success" class="mb-4">{{ saved }} <RouterLink to="/library">Открыть библиотеку</RouterLink></v-alert>
  <template v-if="game">
    <div class="page-heading"><div><h1>{{ game.title }}</h1><p class="subtitle">
      <RouterLink :to="{ name:'studio', params:{id:game.studio.id} }">{{ game.studio.name }}</RouterLink> · {{ game.studio.country }}</p></div></div>
    <div class="panel mb-6"><h2 class="section-title">Об игре</h2><p class="mb-5">{{ game.description }}</p>
      <div class="chips"><v-chip v-for="g in game.genres" :key="g.id" color="secondary" variant="tonal">{{ g.name }}</v-chip></div>
    </div>
    <div class="panel">
      <h2 class="section-title">Доступные платформы</h2>
      <p v-if="!game.platforms.length">Выпусков пока нет.</p>
      <v-table v-else><thead><tr><th>Платформа</th><th>Дата релиза</th><th></th></tr></thead>
        <tbody><tr v-for="release in game.platforms" :key="release.id">
          <td>{{ release.platform.name }}</td><td>{{ release.release_date || 'Не указана' }}</td>
          <td class="text-right"><v-btn color="primary" variant="tonal" :loading="busy===release.id" :disabled="busy!==null" @click="add(release)">Добавить в библиотеку</v-btn></td>
        </tr></tbody>
      </v-table>
    </div>
  </template>
</template>
