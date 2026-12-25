<script setup>
import { onMounted, ref } from 'vue'
import WarriorForm from '../components/WarriorForm.vue'

const warriors = ref([])
const loading = ref(false)
const error = ref('')
const raceNames = { s: 'Студент', d: 'Разработчик', t: 'Тимлид' }

async function fetchWarriors() {
  loading.value = true
  error.value = ''
  try {
    const response = await fetch('http://localhost:8000/warriors/list/')
    if (!response.ok) throw new Error(`Ошибка сервера ${response.status}`)
    const data = await response.json()
    warriors.value = Array.isArray(data.results) ? data.results : []
  } catch (requestError) {
    error.value = requestError instanceof TypeError
      ? 'Не удалось получить список. Проверьте, что backend запущен и разрешён CORS.'
      : requestError.message
  } finally {
    loading.value = false
  }
}

onMounted(fetchWarriors)
</script>

<template>
  <div>
    <h1 class="text-h4 mb-2">Портал воинов онлайн-RPG</h1>
    <p class="text-body-1 mb-6">GET загружает список, POST добавляет нового воина.</p>
    <v-row>
      <v-col cols="12" md="5">
        <WarriorForm @created="fetchWarriors" />
      </v-col>
      <v-col cols="12" md="7">
        <v-card variant="outlined">
          <v-card-title class="d-flex align-center justify-space-between">
            <span>Список воинов</span>
            <v-btn variant="tonal" color="deep-purple" :loading="loading" @click="fetchWarriors">Обновить</v-btn>
          </v-card-title>
          <v-card-text>
            <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>
            <v-progress-linear v-if="loading" indeterminate color="deep-purple" class="mb-4" />
            <v-alert v-if="!loading && !error && warriors.length === 0" type="info" variant="tonal">Список пока пуст.</v-alert>
            <v-list v-else-if="warriors.length" lines="two">
              <v-list-item v-for="warrior in warriors" :key="warrior.id" :title="warrior.name" :subtitle="`Раса: ${raceNames[warrior.race] ?? warrior.race}`">
                <template #prepend><v-icon icon="mdi-shield-account" color="deep-purple" class="mr-3" /></template>
              </v-list-item>
            </v-list>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </div>
</template>
