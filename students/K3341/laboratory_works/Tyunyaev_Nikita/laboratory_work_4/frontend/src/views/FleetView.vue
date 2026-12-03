<template>
  <div>
    <div class="d-flex flex-wrap justify-space-between align-center mb-4 ga-3">
      <div>
        <h1 class="text-h5 font-weight-bold">Парк воздушных судов и авиакомпании</h1>
        <div class="text-caption text-medium-emphasis">
          Учёт самолётов, статусы эксплуатации/ремонта и вложенные данные 1:N по перевозчикам
        </div>
      </div>
      <div class="d-flex ga-2 align-center">
        <v-select
          v-model="statusFilter"
          :items="statusOptions"
          item-title="title"
          item-value="value"
          label="Фильтр по статусу"
          density="compact"
          variant="outlined"
          hide-details
          style="min-width: 190px"
          @update:model-value="loadAircrafts"
        />
        <v-btn v-if="auth.isAuthenticated" color="primary" prepend-icon="mdi-plus" @click="dialog = true">
          Добавить борт
        </v-btn>
      </div>
    </div>

    <v-tabs v-model="tab" color="primary" class="mb-4">
      <v-tab value="aircrafts">Самолёты ({{ aircrafts.length }})</v-tab>
      <v-tab value="airlines">Авиакомпании (1:N)</v-tab>
      <v-tab value="types">Типы самолётов ({{ types.length }})</v-tab>
    </v-tabs>

    <v-window v-model="tab">
      <v-window-item value="aircrafts">
        <v-card elevation="2" rounded="lg">
          <v-table>
            <thead>
              <tr>
                <th>Бортовой номер</th>
                <th>Марка ВС</th>
                <th>Авиакомпания</th>
                <th class="text-right">Мест</th>
                <th class="text-right">Скорость (км/ч)</th>
                <th>Статус</th>
                <th v-if="auth.isAuthenticated">Управление</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="ac in aircrafts" :key="ac.id">
                <td class="font-weight-bold">{{ ac.tail_number }}</td>
                <td>{{ ac.aircraft_type_name }}</td>
                <td>{{ ac.airline_name }}</td>
                <td class="text-right">{{ ac.seats_count }}</td>
                <td class="text-right">{{ ac.flight_speed_kmh }}</td>
                <td>
                  <v-chip size="small" :color="statusColor(ac.status)" variant="tonal">
                    {{ ac.status_display }}
                  </v-chip>
                </td>
                <td v-if="auth.isAuthenticated">
                  <div class="d-flex ga-1">
                    <v-btn
                      v-if="ac.status !== 'repair'"
                      size="small"
                      variant="tonal"
                      color="warning"
                      @click="setStatus(ac, 'repair')"
                    >
                      В ремонт
                    </v-btn>
                    <v-btn
                      v-else
                      size="small"
                      variant="tonal"
                      color="success"
                      @click="setStatus(ac, 'in_service')"
                    >
                      В строй
                    </v-btn>
                  </div>
                </td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-window-item>

      <v-window-item value="airlines">
        <v-row>
          <v-col v-for="al in airlinesNested" :key="al.id" cols="12" md="6">
            <v-card elevation="2" rounded="lg" class="pa-4 h-100">
              <div class="d-flex justify-space-between align-center mb-2">
                <div>
                  <h3 class="text-subtitle-1 font-weight-bold">{{ al.name }}</h3>
                  <div class="text-caption text-medium-emphasis">IATA: {{ al.iata_code }} · {{ al.country }}</div>
                </div>
                <v-chip v-if="al.is_owner" color="primary" size="small">Владелец аэропорта</v-chip>
              </div>
              <v-divider class="my-2" />
              <div class="text-caption font-weight-bold mb-1">Самолёты ({{ al.aircrafts.length }}):</div>
              <div class="d-flex flex-wrap ga-1 mb-3">
                <v-chip
                  v-for="ac in al.aircrafts"
                  :key="ac.id"
                  size="x-small"
                  :color="statusColor(ac.status)"
                >
                  {{ ac.tail_number }} ({{ ac.aircraft_type_name }})
                </v-chip>
              </div>
              <div class="text-caption font-weight-bold mb-1">Сотрудники ({{ al.employees.length }}):</div>
              <div class="text-caption text-medium-emphasis">
                В штате: {{ al.employees.filter((e) => e.is_employed).length }},
                уволено: {{ al.employees.filter((e) => !e.is_employed).length }}
              </div>
            </v-card>
          </v-col>
        </v-row>
      </v-window-item>

      <v-window-item value="types">
        <v-card elevation="2" rounded="lg">
          <v-table>
            <thead>
              <tr>
                <th>Марка ВС</th>
                <th>Производитель</th>
                <th class="text-right">Мест</th>
                <th class="text-right">Скорость (км/ч)</th>
                <th class="text-right">Макс. дальность (км)</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="t in types" :key="t.id">
                <td class="font-weight-bold">{{ t.name }}</td>
                <td>{{ t.manufacturer }}</td>
                <td class="text-right">{{ t.seats_count }}</td>
                <td class="text-right">{{ t.cruise_speed_kmh }}</td>
                <td class="text-right">{{ t.max_range_km }}</td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-window-item>
    </v-window>

    <v-dialog v-model="dialog" max-width="480">
      <v-card rounded="lg" class="pa-5">
        <v-card-title class="px-0">Регистрация нового самолёта</v-card-title>
        <v-form @submit.prevent="createAircraft">
          <v-text-field v-model="form.tail_number" label="Бортовой номер (напр. RA-73999)" variant="outlined" required />
          <v-select
            v-model="form.aircraft_type"
            :items="types"
            item-title="name"
            item-value="id"
            label="Тип самолёта"
            variant="outlined"
            required
          />
          <v-select
            v-model="form.airline"
            :items="airlinesNested"
            item-title="name"
            item-value="id"
            label="Авиакомпания"
            variant="outlined"
            required
          />
          <v-select
            v-model="form.status"
            :items="statusOptions.slice(1)"
            item-title="title"
            item-value="value"
            label="Статус"
            variant="outlined"
          />
          <div class="d-flex justify-end ga-2 mt-2">
            <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
            <v-btn type="submit" color="primary">Добавить</v-btn>
          </div>
        </v-form>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { inject, onMounted, reactive, ref } from 'vue'
import { airportApi, extractApiError, unwrapList } from '@/api/client'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const notify = inject('notify')

const tab = ref('aircrafts')
const aircrafts = ref([])
const airlinesNested = ref([])
const types = ref([])
const statusFilter = ref('')
const dialog = ref(false)

const statusOptions = [
  { title: 'Все статусы', value: '' },
  { title: 'В эксплуатации', value: 'in_service' },
  { title: 'В ремонте', value: 'repair' },
  { title: 'Списан', value: 'decommissioned' }
]

const form = reactive({
  tail_number: '',
  aircraft_type: null,
  airline: null,
  status: 'in_service'
})

function statusColor(st) {
  if (st === 'in_service') return 'success'
  if (st === 'repair') return 'warning'
  return 'grey'
}

async function loadAircrafts() {
  const params = statusFilter.value ? { status: statusFilter.value } : {}
  const { data } = await airportApi.getAircrafts(params)
  aircrafts.value = unwrapList(data)
}

async function loadAll() {
  try {
    const [alRes, tpRes] = await Promise.all([
      airportApi.getAirlinesNested(),
      airportApi.getAircraftTypes()
    ])
    airlinesNested.value = unwrapList(alRes.data)
    types.value = unwrapList(tpRes.data)
    if (!form.aircraft_type && types.value.length) form.aircraft_type = types.value[0].id
    if (!form.airline && airlinesNested.value.length) form.airline = airlinesNested.value[0].id
    await loadAircrafts()
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function setStatus(ac, newStatus) {
  try {
    await airportApi.updateAircraft(ac.id, { status: newStatus })
    notify(`Статус борта ${ac.tail_number} обновлён`)
    await loadAll()
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function createAircraft() {
  try {
    await airportApi.createAircraft(form)
    form.tail_number = ''
    dialog.value = false
    notify('Самолёт добавлен')
    await loadAll()
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

onMounted(loadAll)
</script>
