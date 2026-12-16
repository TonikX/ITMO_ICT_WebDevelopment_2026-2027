<script setup>
import { computed, onMounted, ref } from 'vue'
import apiClient from '../api/client.js'
import RouteDetailsDialog from '../components/RouteDetailsDialog.vue'
import RouteFormDialog from '../components/RouteFormDialog.vue'
import RouteStatusDialog from '../components/RouteStatusDialog.vue'

const routes = ref([])
const loading = ref(true)
const loadError = ref('')
const selectedStatus = ref('')
const activeDialog = ref('')
const selectedRoute = ref(null)

const headers = [
  { title: '№', key: 'route_number' },
  { title: 'Начальный пункт', key: 'start_point' },
  { title: 'Конечный пункт', key: 'end_point' },
  { title: 'Начало движения', key: 'service_start_time' },
  { title: 'Конец движения', key: 'service_end_time' },
  { title: 'Интервал, мин', key: 'interval_minutes' },
  { title: 'Длительность, мин', key: 'duration_minutes' },
  { title: 'Активность', key: 'is_active' },
  { title: 'Действия', key: 'actions', align: 'end' },
]

const statusOptions = [
  { title: 'Все маршруты', value: '' },
  { title: 'Активен', value: true },
  { title: 'Неактивен', value: false },
]

const visibleRoutes = computed(function filterRoutes() {
  if (selectedStatus.value === '') {
    return routes.value
  }
  return routes.value.filter(route => route.is_active === selectedStatus.value)
})

async function loadRoutes() {
  loading.value = true
  loadError.value = ''

  try {
    const response = await apiClient.get('/api/routes/')
    routes.value = response.data
  } catch (error) {
    loadError.value = error.userMessage
    if (error.response?.status === 403) {
      loadError.value = 'У вашей учётной записи нет доступа к управлению автопарком.'
    }
  } finally {
    loading.value = false
  }
}

function openDialog(dialog, route = null) {
  selectedRoute.value = route
  activeDialog.value = dialog
}

function closeDialog() {
  let buttonId = 'add-route'
  if (selectedRoute.value) {
    buttonId = `route-actions-${selectedRoute.value.route_id}`
  }
  activeDialog.value = ''
  selectedRoute.value = null
  const button = document.getElementById(buttonId)
  const filter = document.getElementById('route-status-filter')
  const focusTarget = button || filter
  focusTarget?.focus()
}

function showSavedRoute(route) {
  const index = routes.value.findIndex(item => item.route_id === route.route_id)
  if (index === -1) {
    routes.value.push(route)
  } else {
    routes.value[index] = route
  }
}

onMounted(loadRoutes)
</script>

<template>
  <div class="d-flex flex-column align-end ga-2 mb-4">
    <v-btn id="add-route" color="primary" :disabled="loading || !!loadError" @click="openDialog('form')">
      Добавить маршрут
    </v-btn>
    <v-btn v-if="!loadError" variant="text" color="primary" @click="selectedStatus = ''">
      Сбросить фильтры
    </v-btn>
  </div>

  <v-alert v-if="loadError" type="error" variant="tonal">
    {{ loadError }}
    <div class="mt-2">
      <v-btn variant="text" @click="loadRoutes">Повторить</v-btn>
    </div>
  </v-alert>

  <v-card v-else color="surface">
    <div class="route-filters pa-4">
      <v-select
        id="route-status-filter"
        v-model="selectedStatus"
        :items="statusOptions"
        aria-label="Активность маршрута"
        class="filter-select"
        color="primary"
        bg-color="surface"
        rounded="lg"
        density="comfortable"
        hide-details
      />
    </div>

    <v-data-table
      :headers="headers"
      :items="visibleRoutes"
      :loading="loading"
      :items-per-page="-1"
      item-value="route_id"
      disable-sort
      hide-default-footer
      loading-text="Загрузка маршрутов…"
    >
      <template #item.service_start_time="{ item }">
        {{ item.service_start_time.slice(0, 5) }}
      </template>
      <template #item.service_end_time="{ item }">
        {{ item.service_end_time.slice(0, 5) }}
      </template>
      <template #item.is_active="{ item }">
        <v-chip :color="item.is_active ? 'success' : 'muted'" size="small" variant="tonal">
          {{ item.is_active ? 'Активен' : 'Неактивен' }}
        </v-chip>
      </template>
      <template #item.actions="{ item }">
        <v-menu>
          <template #activator="{ props }">
            <v-btn
              v-bind="props"
              :id="`route-actions-${item.route_id}`"
              variant="text"
              color="primary"
              :aria-label="`Действия: маршрут №${item.route_number}`"
            >
              Действия
            </v-btn>
          </template>
          <v-list density="compact">
            <v-list-item title="Подробнее" @click="openDialog('details', item)" />
            <v-list-item title="Редактировать" @click="openDialog('form', item)" />
            <v-list-item
              :title="item.is_active ? 'Закрыть маршрут' : 'Открыть маршрут'"
              :class="{ 'text-error': item.is_active }"
              @click="openDialog('status', item)"
            />
          </v-list>
        </v-menu>
      </template>
      <template #no-data>
        <div class="pa-4">
          <span v-if="routes.length === 0">Маршруты не найдены.</span>
          <span v-else>По заданным условиям ничего не найдено.</span>
        </div>
      </template>
    </v-data-table>
  </v-card>

  <RouteFormDialog
    v-if="activeDialog === 'form'"
    :route="selectedRoute"
    @close="closeDialog"
    @saved="showSavedRoute"
  />
  <RouteDetailsDialog
    v-if="activeDialog === 'details'"
    :route-id="selectedRoute.route_id"
    @close="closeDialog"
  />
  <RouteStatusDialog
    v-if="activeDialog === 'status'"
    :route="selectedRoute"
    @close="closeDialog"
    @saved="showSavedRoute"
  />
</template>

<style scoped>
.route-filters {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr)) minmax(0, 1.4fr);
  gap: 16px;
  border-bottom: 1px solid rgb(var(--v-theme-outline));
}

@media (max-width: 760px) {
  .route-filters {
    grid-template-columns: 1fr;
  }
}
</style>
