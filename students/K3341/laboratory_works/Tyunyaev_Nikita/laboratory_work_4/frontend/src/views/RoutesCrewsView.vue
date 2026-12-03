<template>
  <div>
    <h1 class="text-h5 font-weight-bold mb-4">Маршруты и экипажи (связи M2M)</h1>

    <v-row>
      <v-col cols="12" lg="6">
        <v-card elevation="2" rounded="lg" class="pa-4 h-100">
          <div class="d-flex justify-space-between align-center mb-3">
            <h2 class="text-subtitle-1 font-weight-bold">
              Маршруты и допустимые типы самолётов (M2M)
            </h2>
            <v-btn v-if="auth.isAuthenticated" size="small" color="primary" prepend-icon="mdi-plus" @click="routeDialog = true">
              Маршрут
            </v-btn>
          </div>
          <v-table density="comfortable">
            <thead>
              <tr>
                <th>Код</th>
                <th>Направление</th>
                <th class="text-right">Дистанция</th>
                <th>Типы ВС</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="rt in routes" :key="rt.id">
                <td class="font-weight-bold">{{ rt.code }}</td>
                <td>{{ rt.departure_city }} → {{ rt.destination_city }}</td>
                <td class="text-right">{{ rt.distance_km }} км</td>
                <td>
                  <v-chip
                    v-for="t in rt.allowed_aircraft_types"
                    :key="t.id"
                    size="x-small"
                    color="primary"
                    variant="tonal"
                    class="ma-1"
                  >
                    {{ t.name }}
                  </v-chip>
                </td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>

      <v-col cols="12" lg="6">
        <v-card elevation="2" rounded="lg" class="pa-4 h-100">
          <div class="d-flex justify-space-between align-center mb-3">
            <h2 class="text-subtitle-1 font-weight-bold">
              Экипажи и состав участников (M2M through)
            </h2>
            <v-btn v-if="auth.isAuthenticated" size="small" color="secondary" prepend-icon="mdi-plus" @click="crewDialog = true">
              Экипаж
            </v-btn>
          </div>

          <v-card
            v-for="cr in crews"
            :key="cr.id"
            variant="outlined"
            rounded="lg"
            class="pa-3 mb-3"
          >
            <div class="d-flex justify-space-between align-center mb-2">
              <div>
                <strong>{{ cr.name }}</strong>
                <span class="text-caption text-medium-emphasis ml-2">{{ cr.airline?.name }}</span>
              </div>
              <span class="text-caption">Сформирован: {{ cr.formed_at }}</span>
            </div>

            <v-list density="compact" class="py-0">
              <v-list-item
                v-for="m in cr.crew_memberships"
                :key="m.id"
                class="px-1"
              >
                <v-list-item-title class="text-body-2">
                  {{ m.employee.full_name }}
                </v-list-item-title>
                <v-list-item-subtitle class="text-caption">
                  {{ m.role_display }}
                </v-list-item-subtitle>
                <template #append v-if="auth.isAuthenticated">
                  <v-btn
                    icon="mdi-close"
                    size="x-small"
                    variant="text"
                    color="error"
                    @click="removeMember(m.id)"
                  />
                </template>
              </v-list-item>
            </v-list>

            <v-form v-if="auth.isAuthenticated" class="d-flex ga-2 mt-2" @submit.prevent="addMember(cr.id)">
              <v-select
                v-model="memberAdd[cr.id].employee"
                :items="employees"
                item-title="full_name"
                item-value="id"
                label="Добавить сотрудника"
                density="compact"
                variant="outlined"
                hide-details
                required
              />
              <v-select
                v-model="memberAdd[cr.id].role_in_crew"
                :items="crewRoles"
                item-title="title"
                item-value="value"
                label="Роль"
                density="compact"
                variant="outlined"
                hide-details
                style="max-width: 170px"
              />
              <v-btn type="submit" size="small" color="primary" class="align-self-center">+</v-btn>
            </v-form>
          </v-card>
        </v-card>
      </v-col>
    </v-row>

    <!-- Диалог нового маршрута -->
    <v-dialog v-model="routeDialog" max-width="480">
      <v-card rounded="lg" class="pa-5">
        <v-card-title class="px-0">Новый маршрут</v-card-title>
        <v-form @submit.prevent="createRoute">
          <v-text-field v-model="routeForm.code" label="Код маршрута (напр. LED-OVB)" variant="outlined" required />
          <v-text-field v-model="routeForm.departure_city" label="Пункт вылета" variant="outlined" required />
          <v-text-field v-model="routeForm.destination_city" label="Пункт назначения" variant="outlined" required />
          <v-text-field v-model.number="routeForm.distance_km" label="Расстояние (км)" type="number" min="10" variant="outlined" required />
          <v-select
            v-model="routeForm.allowed_aircraft_types"
            :items="types"
            item-title="name"
            item-value="id"
            label="Допустимые типы самолётов"
            variant="outlined"
            multiple
            chips
            required
          />
          <div class="d-flex justify-end ga-2 mt-2">
            <v-btn variant="text" @click="routeDialog = false">Отмена</v-btn>
            <v-btn type="submit" color="primary">Создать</v-btn>
          </div>
        </v-form>
      </v-card>
    </v-dialog>

    <!-- Диалог нового экипажа -->
    <v-dialog v-model="crewDialog" max-width="460">
      <v-card rounded="lg" class="pa-5">
        <v-card-title class="px-0">Новый экипаж</v-card-title>
        <v-form @submit.prevent="createCrew">
          <v-text-field v-model="crewForm.name" label="Название экипажа" variant="outlined" required />
          <v-select
            v-model="crewForm.airline"
            :items="airlines"
            item-title="name"
            item-value="id"
            label="Авиакомпания"
            variant="outlined"
            required
          />
          <div class="d-flex justify-end ga-2 mt-2">
            <v-btn variant="text" @click="crewDialog = false">Отмена</v-btn>
            <v-btn type="submit" color="secondary">Создать</v-btn>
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

const routes = ref([])
const crews = ref([])
const types = ref([])
const airlines = ref([])
const employees = ref([])
const memberAdd = reactive({})

const routeDialog = ref(false)
const crewDialog = ref(false)

const crewRoles = [
  { title: 'Командир корабля', value: 'commander' },
  { title: 'Второй пилот', value: 'copilot' },
  { title: 'Штурман', value: 'navigator' },
  { title: 'Стюард / стюардесса', value: 'steward' }
]

const routeForm = reactive({
  code: '',
  departure_city: '',
  destination_city: '',
  distance_km: 1000,
  allowed_aircraft_types: []
})

const crewForm = reactive({
  name: '',
  airline: null
})

async function loadAll() {
  try {
    const [rtRes, crRes, tpRes, alRes, empRes] = await Promise.all([
      airportApi.getRoutesNested(),
      airportApi.getCrewsNested(),
      airportApi.getAircraftTypes(),
      airportApi.getAirlines(),
      airportApi.getEmployees({ is_employed: true })
    ])
    routes.value = unwrapList(rtRes.data)
    crews.value = unwrapList(crRes.data)
    types.value = unwrapList(tpRes.data)
    airlines.value = unwrapList(alRes.data)
    employees.value = unwrapList(empRes.data)
    for (const cr of crews.value) {
      if (!memberAdd[cr.id]) {
        memberAdd[cr.id] = { employee: null, role_in_crew: 'steward' }
      }
    }
    if (!crewForm.airline && airlines.value.length) crewForm.airline = airlines.value[0].id
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function createRoute() {
  try {
    await airportApi.createRoute(routeForm)
    routeForm.code = ''
    routeForm.departure_city = ''
    routeForm.destination_city = ''
    routeForm.allowed_aircraft_types = []
    routeDialog.value = false
    notify('Маршрут создан')
    await loadAll()
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function createCrew() {
  try {
    await airportApi.createCrew(crewForm)
    crewForm.name = ''
    crewDialog.value = false
    notify('Экипаж создан')
    await loadAll()
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function addMember(crewId) {
  const payload = memberAdd[crewId]
  if (!payload?.employee) return
  try {
    await airportApi.addCrewMember({
      crew: crewId,
      employee: payload.employee,
      role_in_crew: payload.role_in_crew
    })
    payload.employee = null
    notify('Сотрудник добавлен в экипаж')
    await loadAll()
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function removeMember(id) {
  try {
    await airportApi.removeCrewMember(id)
    notify('Участник исключён из экипажа')
    await loadAll()
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

onMounted(loadAll)
</script>
