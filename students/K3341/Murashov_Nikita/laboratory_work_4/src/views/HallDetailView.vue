<!--
  Карточка читального зала (/halls/:id): показатели зала, закреплённые читатели и экземпляры книг в зале.
  Эндпоинты: GET /api/halls/{id}/readers/, GET /api/copies/.
-->
<template>
  <div>
    <div class="d-flex align-center justify-space-between mb-4">
      <v-btn
        to="/halls"
        variant="text"
        prepend-icon="mdi-arrow-left"
        class="px-2"
      >
        Назад к читальным залам
      </v-btn>
      <v-btn
        variant="tonal"
        color="secondary"
        size="small"
        prepend-icon="mdi-refresh"
        :loading="loading"
        @click="reloadAll"
      >
        Обновить
      </v-btn>
    </div>

    <v-progress-linear v-if="loading && !hall" indeterminate color="primary" class="mb-4" />

    <v-alert v-if="!loading && !hall" type="error" variant="tonal">
      Читальный зал не найден или недоступен.
    </v-alert>

    <template v-if="hall">
      <!-- Шапка читального зала -->
      <v-card class="mb-5" variant="outlined">
        <v-card-text class="pa-5">
          <div class="d-flex flex-wrap align-center justify-space-between ga-4 mb-4">
            <div class="d-flex align-center ga-3">
              <v-avatar color="primary" variant="tonal" rounded="lg" size="56">
                <span class="text-h6 font-weight-bold">№{{ hall.number }}</span>
              </v-avatar>
              <div>
                <h1 class="text-h5 font-weight-bold">{{ hall.name }}</h1>
                <div class="text-body-2 text-medium-emphasis">
                  Читальный зал №{{ hall.number }}
                </div>
              </div>
            </div>

            <div class="d-flex flex-wrap ga-3">
              <v-sheet rounded="lg" color="grey-lighten-4" border class="px-4 py-2 text-center" min-width="120">
                <div class="text-h6 font-weight-bold text-high-emphasis">{{ hall.capacity }}</div>
                <div class="text-caption text-medium-emphasis">Вместимость</div>
              </v-sheet>
              <v-sheet rounded="lg" color="grey-lighten-4" border class="px-4 py-2 text-center" min-width="120">
                <div class="text-h6 font-weight-bold text-secondary">
                  {{ hall.current_readers_count }}
                </div>
                <div class="text-caption text-medium-emphasis">Читателей сейчас</div>
              </v-sheet>
              <v-sheet rounded="lg" color="grey-lighten-4" border class="px-4 py-2 text-center" min-width="120">
                <div class="text-h6 font-weight-bold text-primary">
                  {{ hall.current_copies_count }}
                </div>
                <div class="text-caption text-medium-emphasis">Экземпляров</div>
              </v-sheet>
            </div>
          </div>

          <div>
            <div class="d-flex justify-space-between text-caption text-medium-emphasis mb-1">
              <span>Заполненность зала читателями</span>
              <span>{{ hall.current_readers_count }} из {{ hall.capacity }} ({{ occupancyPercent }}%)</span>
            </div>
            <v-progress-linear
              :model-value="Math.min(occupancyPercent, 100)"
              :color="occupancyColor"
              height="8"
              rounded
            />
          </div>
        </v-card-text>
      </v-card>

      <!-- Вкладки: Закреплённые читатели / Экземпляры в зале -->
      <v-card variant="outlined">
        <v-tabs v-model="activeTab" color="primary" bg-color="transparent">
          <v-tab value="readers" prepend-icon="mdi-account-group-outline">
            Закреплённые читатели ({{ readers.length }})
          </v-tab>
          <v-tab value="copies" prepend-icon="mdi-bookshelf">
            Экземпляры в зале ({{ hallCopies.length }})
          </v-tab>
        </v-tabs>
        <v-divider />

        <v-window v-model="activeTab">
          <!-- Вкладка 1: Закреплённые читатели -->
          <v-window-item value="readers">
            <v-card-text class="pb-0">
              <v-text-field
                v-model="readerSearch"
                label="Быстрый поиск по билету или ФИО"
                prepend-inner-icon="mdi-magnify"
                variant="outlined"
                density="compact"
                clearable
                hide-details
                class="mb-2"
                style="max-width: 380px"
              />
            </v-card-text>

            <v-data-table
              :headers="readerHeaders"
              :items="readers"
              :search="readerSearch || ''"
              :loading="loading"
              item-value="id"
              hover
              no-data-text="В этом зале сейчас нет закреплённых читателей"
              loading-text="Загрузка списка читателей..."
              items-per-page-text="Записей на странице:"
            >
              <template #item.ticket_number="{ item }">
                <v-chip size="small" color="primary" variant="tonal">
                  {{ item.ticket_number }}
                </v-chip>
              </template>

              <template #item.education="{ item }">
                {{ translateEducation(item.education) }}
              </template>

              <template #item.has_academic_degree="{ item }">
                <v-chip
                  size="small"
                  :color="item.has_academic_degree ? 'success' : 'default'"
                  :variant="item.has_academic_degree ? 'tonal' : 'outlined'"
                >
                  {{ item.has_academic_degree ? 'Есть' : 'Нет' }}
                </v-chip>
              </template>

              <template #item.birth_date="{ item }">
                {{ formatDate(item.birth_date) }}
              </template>
            </v-data-table>
          </v-window-item>

          <!-- Вкладка 2: Экземпляры в зале -->
          <v-window-item value="copies">
            <v-card-text class="pb-0">
              <v-text-field
                v-model="copySearch"
                label="Быстрый поиск по инвентарному номеру, названию или шифру"
                prepend-inner-icon="mdi-magnify"
                variant="outlined"
                density="compact"
                clearable
                hide-details
                class="mb-2"
                style="max-width: 440px"
              />
            </v-card-text>

            <v-data-table
              :headers="copyHeaders"
              :items="hallCopies"
              :search="copySearch || ''"
              :loading="loadingCopies"
              item-value="id"
              hover
              no-data-text="В этом зале сейчас нет экземпляров книг"
              loading-text="Загрузка экземпляров..."
              items-per-page-text="Записей на странице:"
            >
              <template #item.inventory_number="{ item }">
                <span class="font-weight-medium">{{ item.inventory_number }}</span>
              </template>

              <template #item.book_title="{ item }">
                <router-link
                  :to="`/books/${item.book}`"
                  class="text-primary font-weight-medium text-decoration-none hall-detail-link"
                >
                  {{ item.book_title }}
                </router-link>
              </template>

              <template #item.book_cipher="{ item }">
                <v-chip size="small" variant="outlined">
                  {{ item.book_cipher }}
                </v-chip>
              </template>

              <template #item.status="{ item }">
                <v-chip
                  size="small"
                  :color="copyStatusMeta(item.status).color"
                  variant="flat"
                >
                  {{ copyStatusMeta(item.status).label }}
                </v-chip>
              </template>
            </v-data-table>
          </v-window-item>
        </v-window>
      </v-card>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useNotifyStore } from '../stores/notify'
import { getCopies, getHallReaders } from '../api/library'

const route = useRoute()
const notify = useNotifyStore()

const hallId = computed(() => Number(route.params.id))

const hall = ref(null)
const readers = ref([])
const hallCopies = ref([])

const loading = ref(false)
const loadingCopies = ref(false)
const activeTab = ref('readers')
const readerSearch = ref('')
const copySearch = ref('')

const readerHeaders = [
  { title: 'Билет', key: 'ticket_number' },
  { title: 'ФИО', key: 'full_name' },
  { title: 'Образование', key: 'education' },
  { title: 'Учёная степень', key: 'has_academic_degree', align: 'center' },
  { title: 'Дата рождения', key: 'birth_date' },
]

const copyHeaders = [
  { title: 'Инвентарный номер', key: 'inventory_number' },
  { title: 'Книга', key: 'book_title' },
  { title: 'Шифр', key: 'book_cipher' },
  { title: 'Статус', key: 'status', align: 'center' },
]

const occupancyPercent = computed(() => {
  if (!hall.value || !hall.value.capacity) return 0
  return Math.round((hall.value.current_readers_count / hall.value.capacity) * 100)
})

const occupancyColor = computed(() => {
  if (occupancyPercent.value >= 90) return 'error'
  if (occupancyPercent.value >= 70) return 'warning'
  return 'success'
})

const EDUCATION_LABELS = {
  primary: 'Начальное',
  secondary: 'Среднее',
  higher: 'Высшее',
}

function translateEducation(value) {
  return EDUCATION_LABELS[value] || value || '—'
}

function copyStatusMeta(status) {
  switch (status) {
    case 'in_hall':
      return { label: 'В зале', color: 'success' }
    case 'on_loan':
      return { label: 'На руках', color: 'warning' }
    case 'written_off':
      return { label: 'Списан', color: 'grey' }
    default:
      return { label: status || '—', color: 'default' }
  }
}

function formatDate(isoDate) {
  if (!isoDate) return '—'
  const parts = String(isoDate).split('-')
  if (parts.length === 3) {
    return `${parts[2]}.${parts[1]}.${parts[0]}`
  }
  const date = new Date(isoDate)
  if (Number.isNaN(date.getTime())) return isoDate
  return new Intl.DateTimeFormat('ru-RU').format(date)
}

function normalizeList(data) {
  return Array.isArray(data) ? data : data?.results || []
}

// Загружает карточку зала вместе со списком активных закреплённых читателей (1:N).
async function fetchHallDetails() {
  loading.value = true
  try {
    const { data } = await getHallReaders(hallId.value)
    hall.value = data
    readers.value = Array.isArray(data.readers) ? data.readers : []
  } catch (err) {
    notify.error(err)
  } finally {
    loading.value = false
  }
}

// Загружает экземпляры фонда и отбирает находящиеся в текущем зале на стороне клиента.
async function fetchHallCopies() {
  loadingCopies.value = true
  try {
    const { data } = await getCopies()
    const list = normalizeList(data)
    hallCopies.value = list.filter((copy) => copy.current_hall?.id === hallId.value)
  } catch (err) {
    notify.error(err)
  } finally {
    loadingCopies.value = false
  }
}

async function reloadAll() {
  await Promise.all([fetchHallDetails(), fetchHallCopies()])
}

watch(hallId, () => {
  if (!Number.isNaN(hallId.value)) {
    reloadAll()
  }
})

onMounted(reloadAll)
</script>

<style scoped>
.hall-detail-link:hover {
  text-decoration: underline !important;
}
</style>
