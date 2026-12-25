<template>
  <div>
    <div class="kasumori-brand-sub mb-1">KASUMORI • FOREST RESIDENCE</div>
    <h1 class="kasumori-page-title">Панель администратора</h1>
    <hr class="kasumori-divider" />

    <v-alert v-if="errorMessage" variant="flat" class="kasumori-alert-error mb-4">
      {{ errorMessage }}
    </v-alert>

    <v-row class="mb-4">
      <v-col cols="12" md="4">
        <v-card class="kasumori-card pa-5 h-100 d-flex flex-column justify-space-between">
          <div>
            <div class="kasumori-label">Свободные номера</div>
            <div class="kasumori-kpi mt-2">
              {{ freeRooms.free_rooms_count ?? '—' }} / {{ freeRooms.total_rooms_count ?? '—' }}
            </div>
            <div class="mt-2" style="font-size: 12px; color: #059669; font-weight: 600;">
              Доступны к заселению сейчас
            </div>
          </div>
          <div class="mt-5">
            <v-btn to="/stays" height="40" block class="kasumori-btn">
              Поселить клиента
            </v-btn>
          </div>
        </v-card>
      </v-col>

      <v-col cols="12" md="4">
        <v-card class="kasumori-card pa-5 h-100 d-flex flex-column justify-space-between">
          <div>
            <div class="kasumori-label">Квартальный доход (тек.)</div>
            <div class="kasumori-kpi mt-2">
              {{ report ? `${Number(report.total_hotel_income || 0).toLocaleString('ru-RU')} ₽` : '—' }}
            </div>
            <div class="mt-2" style="font-size: 12px; color: #75716B; font-weight: 500;">
              {{ report ? `${report.quarter} кв. ${report.year}` : '' }}
            </div>
          </div>
          <div class="mt-5">
            <v-btn to="/reports" height="40" block class="kasumori-btn-outline">
              Открыть отчёт
            </v-btn>
          </div>
        </v-card>
      </v-col>

      <v-col cols="12" md="4">
        <v-card class="kasumori-card pa-5 h-100 d-flex flex-column justify-space-between">
          <div>
            <div class="kasumori-label">Текущая сессия</div>
            <div class="mt-2" style="font-size: 18px; font-weight: 700; color: #181A1B; line-height: 32px;">
              {{ authState.user?.username || '...' }}
            </div>
            <div class="mt-2" style="font-size: 12px; color: #75716B;">
              {{ authState.user?.email || 'Email не указан' }}
            </div>
          </div>
          <div class="mt-5">
            <v-btn to="/profile" height="40" block class="kasumori-btn-outline">
              Профиль
            </v-btn>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <div class="kasumori-section-title mb-3">&gt; Основные разделы</div>
    <v-row>
      <v-col v-for="card in quickLinks" :key="card.to" cols="12" sm="6" md="3">
        <v-card class="kasumori-card pa-5 h-100 d-flex flex-column justify-space-between">
          <div>
            <v-icon :icon="card.icon" color="#3A4D39" size="26" class="mb-2" />
            <div style="font-size: 15px; font-weight: 700; color: #181A1B;">{{ card.title }}</div>
            <div class="mt-1" style="font-size: 12px; color: #75716B; line-height: 1.4;">{{ card.desc }}</div>
          </div>
          <div class="mt-5">
            <v-btn :to="card.to" height="38" block class="kasumori-btn-outline">
              Открыть
            </v-btn>
          </div>
        </v-card>
      </v-col>
    </v-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { formatApiError } from '@/services/api'
import { authState, fetchCurrentUser } from '@/services/auth'

const freeRooms = ref({})
const report = ref(null)
const errorMessage = ref('')

const quickLinks = [
  { title: 'Номера', desc: 'Управление номерным фондом и статусом', to: '/rooms', icon: 'mdi-bed-outline' },
  { title: 'Клиенты', desc: 'База гостей, документы, города', to: '/clients', icon: 'mdi-account-group-outline' },
  { title: 'Персонал', desc: 'Приём на работу и увольнение', to: '/employees', icon: 'mdi-badge-account-outline' },
  { title: 'Расписание', desc: 'График уборки этажей по дням', to: '/schedules', icon: 'mdi-calendar-check-outline' },
]

onMounted(async () => {
  try {
    if (!authState.user) {
      await fetchCurrentUser()
    }
    const [frRes, repRes] = await Promise.all([
      api.get('/api/queries/free-rooms/'),
      api.get('/api/reports/quarterly/'),
    ])
    freeRooms.value = frRes.data
    report.value = repRes.data
  } catch (err) {
    errorMessage.value = formatApiError(err)
  }
})
</script>