<template>
  <div class="dashboard">
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-7">
      <div>
        <div class="text-overline text-primary font-weight-bold">ОБЗОР ЗООПАРКА</div>
        <h1 class="text-h4 font-weight-bold">Панель управления</h1>
        <p class="text-body-2 text-medium-emphasis mt-1">
          {{ auth.user?.username }}! Ваш зоопарк под контролем — вот сводка.
        </p>
      </div>
    </div>

    <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-5" closable>
      {{ errorMessage }}
    </v-alert>

    <v-row>
      <v-col cols="12" sm="6" lg="4">
        <v-card rounded="lg" class="stat-card" elevation="0">
          <v-card-text class="d-flex align-center justify-space-between pa-5">
            <div>
              <div class="text-body-2 text-medium-emphasis">Всего животных</div>
              <div class="text-h4 font-weight-bold mt-2">{{ loading ? '—' : animals.length }}</div>
              <div class="text-caption text-medium-emphasis mt-1">По данным Django API</div>
            </div>
            <v-avatar color="primary" variant="tonal" size="54" rounded="lg">
              <v-icon icon="mdi-paw" size="28" />
            </v-avatar>
          </v-card-text>
        </v-card>
      </v-col>
      <v-col cols="12" sm="6" lg="4">
        <v-card rounded="lg" class="stat-card" elevation="0">
          <v-card-text class="d-flex align-center justify-space-between pa-5">
            <div>
              <div class="text-body-2 text-medium-emphasis">Виды животных</div>
              <div class="text-h4 font-weight-bold mt-2">{{ loading ? '—' : speciesCount }}</div>
              <div class="text-caption text-medium-emphasis mt-1">Уникальные виды в списке</div>
            </div>
            <v-avatar color="success" variant="tonal" size="54" rounded="lg">
              <v-icon icon="mdi-leaf" size="28" />
            </v-avatar>
          </v-card-text>
        </v-card>
      </v-col>
      <v-col cols="12" sm="6" lg="4">
        <v-card rounded="lg" class="stat-card" elevation="0">
          <v-card-text class="d-flex align-center justify-space-between pa-5">
            <div>
              <div class="text-body-2 text-medium-emphasis">Зоны обитания</div>
              <div class="text-h4 font-weight-bold mt-2">{{ loading ? '—' : habitatCount }}</div>
              <div class="text-caption text-medium-emphasis mt-1">Зоны, связанные с животными</div>
            </div>
            <v-avatar color="warning" variant="tonal" size="54" rounded="lg">
              <v-icon icon="mdi-map-marker-radius-outline" size="28" />
            </v-avatar>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <div class="text-h6 font-weight-bold mt-7 mb-3">Разделы системы</div>
    <v-row class="mb-2">
      <v-col v-for="item in sectionLinks" :key="item.to" cols="12" sm="6" lg="3">
        <v-card :to="item.to" rounded="lg" elevation="0" border class="h-100">
          <v-card-text class="d-flex align-center ga-3 pa-4"><v-avatar color="primary" variant="tonal" rounded="lg"><v-icon :icon="item.icon"/></v-avatar><div class="font-weight-medium">{{ item.title }}</div><v-spacer/><v-icon icon="mdi-chevron-right" color="medium-emphasis"/></v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <v-card rounded="lg" elevation="0" class="mt-5">
      <v-card-text class="d-flex flex-wrap align-center justify-space-between ga-2 pa-5">
        <div>
          <div class="text-h6 font-weight-bold">Последние записи</div>
          <div class="text-body-2 text-medium-emphasis">Недавно полученные записи животных</div>
        </div>
        <v-btn variant="text" color="primary" append-icon="mdi-arrow-right" to="/animals">Все животные</v-btn>
      </v-card-text>
      <v-divider />
      <v-progress-linear v-if="loading" indeterminate color="primary" />
      <v-table>
        <thead><tr><th>Кличка</th><th>Пол</th><th>ID вида</th><th>ID зоны</th></tr></thead>
        <tbody>
          <tr v-for="animal in recentAnimals" :key="animal.id_animal">
            <td class="font-weight-medium">{{ animal.name }}</td>
            <td>{{ animal.gender === 'M' ? 'Самец' : 'Самка' }}</td>
            <td>{{ animal.species }}</td>
            <td>{{ animal.habitat_zone }}</td>
          </tr>
          <tr v-if="!loading && !animals.length"><td colspan="4" class="text-center py-6">Нет данных</td></tr>
        </tbody>
      </v-table>
    </v-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { animalsApi, type Animal } from '@/api/animals'
import { getApiError } from '@/api/http'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const animals = ref<Animal[]>([])
const loading = ref(false)
const errorMessage = ref('')
const speciesCount = computed(() => new Set(animals.value.map((animal) => animal.species)).size)
const habitatCount = computed(() => new Set(animals.value.map((animal) => animal.habitat_zone)).size)
const recentAnimals = computed(() => animals.value.slice(0, 5))
const sectionLinks = [
  { title: 'Справочники', icon: 'mdi-book-multiple-outline', to: '/directories' },
  { title: 'Структура и размещение', icon: 'mdi-office-building-outline', to: '/zoo-structure' },
  { title: 'Сотрудники', icon: 'mdi-account-group-outline', to: '/staff' },
  { title: 'Приобретение и аренда', icon: 'mdi-handshake-outline', to: '/acquisitions-rentals' },
]

async function loadDashboard(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    animals.value = await animalsApi.list()
  } catch (error) {
    errorMessage.value = getApiError(error)
  } finally {
    loading.value = false
  }
}

onMounted(loadDashboard)
</script>

<style scoped>
.stat-card { border: 1px solid #e8edf4; }
.dashboard { max-width: 1440px; margin: 0 auto; }
</style>
