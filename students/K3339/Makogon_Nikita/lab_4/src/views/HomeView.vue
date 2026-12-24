<script setup>
import { ref, onMounted } from 'vue'
import api, { extractApiError } from '../api/client'

const loading = ref(false)
const error = ref('')
const stats = ref({
  freeRooms: 0,
  totalRooms: 0,
  activeStays: 0,
  activeStaff: 0,
})

function unwrapList(data) {
  return Array.isArray(data) ? data : data?.results || []
}

async function loadStats() {
  loading.value = true
  error.value = ''
  try {
    const [freeRes, staysRes, staffRes] = await Promise.all([
      api.get('/api/analytics/free-rooms/'),
      api.get('/api/stays/'),
      api.get('/api/staff/'),
    ])
    const stays = unwrapList(staysRes.data)
    const staff = unwrapList(staffRes.data)
    stats.value = {
      freeRooms: freeRes.data.free_rooms_count,
      totalRooms: freeRes.data.total_rooms_count,
      activeStays: stays.filter((s) => s.check_out_date === null).length,
      activeStaff: staff.filter((s) => s.is_active).length,
    }
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить сводку.')
  } finally {
    loading.value = false
  }
}

onMounted(loadStats)
</script>

<template>
  <div>
    <h1 class="text-h5 font-weight-bold mb-4">Сводка гостиницы</h1>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">
      {{ error }}
    </v-alert>

    <v-row>
      <v-col cols="12" sm="6" md="4">
        <v-card class="pa-5" elevation="1" :loading="loading">
          <div class="d-flex align-center justify-space-between">
            <div>
              <div class="text-body-2 text-medium-emphasis">Свободные номера</div>
              <div class="text-h4 font-weight-bold text-primary mt-1">
                {{ stats.freeRooms }} / {{ stats.totalRooms }}
              </div>
            </div>
            <v-icon icon="mdi-bed-outline" size="42" color="primary" />
          </div>
          <v-btn variant="text" color="primary" to="/rooms" class="px-0 mt-2">
            Открыть номерной фонд
          </v-btn>
        </v-card>
      </v-col>

      <v-col cols="12" sm="6" md="4">
        <v-card class="pa-5" elevation="1" :loading="loading">
          <div class="d-flex align-center justify-space-between">
            <div>
              <div class="text-body-2 text-medium-emphasis">Текущих проживаний</div>
              <div class="text-h4 font-weight-bold text-secondary mt-1">
                {{ stats.activeStays }}
              </div>
            </div>
            <v-icon icon="mdi-key-variant" size="42" color="secondary" />
          </div>
          <v-btn variant="text" color="secondary" to="/stays" class="px-0 mt-2">
            Заселение и выселение
          </v-btn>
        </v-card>
      </v-col>

      <v-col cols="12" sm="6" md="4">
        <v-card class="pa-5" elevation="1" :loading="loading">
          <div class="d-flex align-center justify-space-between">
            <div>
              <div class="text-body-2 text-medium-emphasis">Действующих сотрудников</div>
              <div class="text-h4 font-weight-bold text-success mt-1">
                {{ stats.activeStaff }}
              </div>
            </div>
            <v-icon icon="mdi-account-check-outline" size="42" color="success" />
          </div>
          <v-btn variant="text" color="success" to="/staff" class="px-0 mt-2">
            Штат и расписание
          </v-btn>
        </v-card>
      </v-col>
    </v-row>

    <v-card class="pa-5 mt-5" elevation="1">
      <div class="text-subtitle-1 font-weight-bold mb-3">Быстрые переходы</div>
      <div class="d-flex flex-wrap ga-3">
        <v-btn color="primary" prepend-icon="mdi-plus" to="/stays">Оформить заселение</v-btn>
        <v-btn color="secondary" variant="tonal" prepend-icon="mdi-broom" to="/schedule">
          Расписание уборки
        </v-btn>
        <v-btn color="primary" variant="outlined" prepend-icon="mdi-chart-box" to="/analytics">
          Квартальный отчёт и аналитика
        </v-btn>
      </div>
    </v-card>
  </div>
</template>