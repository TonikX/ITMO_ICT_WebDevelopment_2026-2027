<script setup>
import { onMounted, ref } from 'vue'
import apiClient from '../api/client.js'
import { findBusType } from '../utils/busDisplay.js'
import { driverClassName, fullName, todayInMoscow } from '../utils/driverDisplay.js'

const props = defineProps({
  routeId: { type: Number, required: true },
})
const emit = defineEmits(['close'])
const open = ref(true)
const loading = ref(true)
const errorMessage = ref('')
const route = ref(null)
const drivers = ref([])
const buses = ref([])

async function loadDetails() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [routeResponse, assignments, driverList, busList, classes, types] = await Promise.all([
      apiClient.get(`/api/routes/${props.routeId}/`),
      apiClient.get('/api/assignments/'),
      apiClient.get('/api/drivers/'),
      apiClient.get('/api/buses/'),
      apiClient.get('/api/driver-classes/'),
      apiClient.get('/api/bus-types/'),
    ])

    const today = todayInMoscow()
    const driverIds = new Set()
    const busIds = new Set()
    for (const assignment of assignments.data) {
      if (assignment.route !== props.routeId || assignment.start_date > today) {
        continue
      }
      if (assignment.end_date && assignment.end_date < today) {
        continue
      }
      driverIds.add(assignment.driver)
      busIds.add(assignment.bus)
    }

    const assignedDrivers = []
    for (const driver of driverList.data) {
      if (driverIds.has(driver.driver_id)) {
        assignedDrivers.push({
          id: driver.driver_id,
          name: fullName(driver),
          className: driverClassName(classes.data, driver.driver_class),
        })
      }
    }

    const assignedBuses = []
    for (const bus of busList.data) {
      if (busIds.has(bus.bus_id)) {
        const type = findBusType(types.data, bus.bus_type)
        assignedBuses.push({
          id: bus.bus_id,
          number: bus.registration_number,
          typeName: type?.type_name ?? '-',
        })
      }
    }

    route.value = routeResponse.data
    drivers.value = assignedDrivers
    buses.value = assignedBuses
  } catch (error) {
    errorMessage.value = error.userMessage
  } finally {
    loading.value = false
  }
}

onMounted(loadDetails)
</script>

<template>
  <v-dialog
    v-model="open"
    max-width="720"
    scrollable
    aria-labelledby="route-details-title"
    @after-leave="emit('close')"
  >
    <v-card color="surface">
      <v-card-title id="route-details-title" class="px-6 pt-5 pb-3">Сведения о маршруте</v-card-title>
      <v-card-text class="px-6">
        <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка сведений" />
        <v-alert v-else-if="errorMessage" type="error" variant="tonal">
          {{ errorMessage }}
          <div class="mt-2">
            <v-btn variant="text" @click="loadDetails">Повторить</v-btn>
          </div>
        </v-alert>
        <div v-else-if="route" class="details-grid">
          <section>
            <h2 class="text-subtitle-1 font-weight-bold mb-2">Маршрут №{{ route.route_number }}</h2>
            <p><strong>Начальный пункт:</strong> {{ route.start_point }}</p>
            <p><strong>Конечный пункт:</strong> {{ route.end_point }}</p>
            <v-chip :color="route.is_active ? 'success' : 'muted'" size="small" variant="tonal">
              {{ route.is_active ? 'Активен' : 'Неактивен' }}
            </v-chip>
          </section>
          <section>
            <h2 class="text-subtitle-1 font-weight-bold mb-2">Параметры движения</h2>
            <p><strong>Начало:</strong> {{ route.service_start_time.slice(0, 5) }}</p>
            <p><strong>Конец:</strong> {{ route.service_end_time.slice(0, 5) }}</p>
            <p><strong>Интервал:</strong> {{ route.interval_minutes }} мин</p>
            <p><strong>Длительность:</strong> {{ route.duration_minutes }} мин</p>
          </section>
          <section>
            <h2 class="text-subtitle-1 font-weight-bold mb-2">Водители</h2>
            <ul v-if="drivers.length" class="pl-5">
              <li v-for="driver in drivers" :key="driver.id">{{ driver.name }} ({{ driver.className }})</li>
            </ul>
            <p v-else>На сегодня водители не закреплены.</p>
          </section>
          <section>
            <h2 class="text-subtitle-1 font-weight-bold mb-2">Автобусы</h2>
            <ul v-if="buses.length" class="pl-5">
              <li v-for="bus in buses" :key="bus.id">{{ bus.number }} ({{ bus.typeName }})</li>
            </ul>
            <p v-else>На сегодня автобусы не закреплены.</p>
          </section>
        </div>
      </v-card-text>
      <v-card-actions class="justify-end px-6 pb-4">
        <v-btn variant="text" color="primary" @click="open = false">Закрыть</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<style scoped>
.details-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
  overflow-wrap: anywhere;
}

.details-grid p,
.details-grid li {
  margin-bottom: 4px;
}

@media (max-width: 599px) {
  .details-grid {
    grid-template-columns: 1fr;
  }
}
</style>
