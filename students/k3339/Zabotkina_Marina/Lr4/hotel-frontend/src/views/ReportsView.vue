<template>
  <div>
    <div class="d-flex flex-wrap justify-space-between align-end mb-2 ga-3">
      <div>
        <div class="kasumori-brand-sub mb-1">KASUMORI • FOREST RESIDENCE</div>
        <h1 class="kasumori-page-title">Квартальный отчёт</h1>
      </div>
      <v-btn height="40" class="kasumori-btn-outline" prepend-icon="mdi-printer" @click="printReport">
        Печать отчёта
      </v-btn>
    </div>
    <hr class="kasumori-divider" />

    <v-alert v-if="errorMsg" variant="flat" class="kasumori-alert-error mb-4" closable @click:close="errorMsg = ''">
      {{ errorMsg }}
    </v-alert>

    <v-card class="kasumori-card pa-4 mb-5">
      <v-row align="end">
        <v-col cols="12" sm="3">
          <label class="kasumori-label">Год</label>
          <v-text-field
            v-model.number="year"
            type="number"
            min="2020"
            max="2035"
            variant="outlined"
            density="compact"
            single-line
            hide-details
            class="kasumori-input"
          />
        </v-col>
        <v-col cols="12" sm="4">
          <label class="kasumori-label">Квартал</label>
          <v-select
            v-model="quarter"
            :items="quarters"
            item-title="title"
            item-value="value"
            variant="outlined"
            density="compact"
            single-line
            hide-details
            class="kasumori-input"
          />
        </v-col>
        <v-col cols="12" sm="3">
          <v-btn block height="40" class="kasumori-btn" :loading="loading" @click="loadReport">
            Сформировать отчёт
          </v-btn>
        </v-col>
      </v-row>
    </v-card>

    <template v-if="report">
      <v-row class="mb-5">
        <v-col cols="12" md="5">
          <v-card class="kasumori-card pa-5 h-100">
            <div class="kasumori-label">Суммарный доход по гостинице</div>
            <div class="kasumori-kpi mt-2">
              {{ Number(report.total_hotel_income || 0).toLocaleString('ru-RU') }} ₽
            </div>
            <div class="mt-2" style="font-size: 13px; color: #75716B;">
              Период: <strong>{{ report.period }}</strong> ({{ report.quarter }} кв. {{ report.year }})
            </div>
          </v-card>
        </v-col>

        <v-col cols="12" md="7">
          <v-card class="kasumori-card pa-5 h-100">
            <div class="kasumori-label mb-3">Количество номеров на каждом этаже</div>
            <div class="d-flex flex-wrap ga-3">
              <div
                v-for="fl in report.rooms_by_floor"
                :key="fl.floor_number"
                class="pa-3"
                style="background: #FAF8F5; border: 1px solid #E5E0D8; border-radius: 8px; min-width: 120px;"
              >
                <div style="font-size: 11px; color: #75716B; font-weight: 700;">ЭТАЖ {{ fl.floor_number }}</div>
                <div style="font-size: 18px; font-weight: 700; color: #181A1B;">{{ fl.rooms_count }} ном.</div>
              </div>
              <div v-if="!report.rooms_by_floor?.length" style="color: #99948D; font-size: 13px;">
                Этажи не добавлены
              </div>
            </div>
          </v-card>
        </v-col>
      </v-row>

      <div class="kasumori-section-title mb-3">&gt; Детализация по каждому номеру</div>
      <v-table class="kasumori-table">
        <thead>
          <tr>
            <th>Номер комнаты</th>
            <th>Этаж</th>
            <th>Тип номера</th>
            <th>Число клиентов за период</th>
            <th class="text-right">Доход за номер</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in report.rooms_report" :key="row.room_number">
            <td><strong>№ {{ row.room_number }}</strong></td>
            <td>Этаж {{ row.floor }}</td>
            <td>{{ row.type }}</td>
            <td>{{ row.clients_count }}</td>
            <td class="text-right" style="color: #3A4D39; font-weight: 900;">
              {{ Number(row.income || 0).toLocaleString('ru-RU') }} ₽
            </td>
          </tr>
          <tr v-if="!report.rooms_report?.length">
            <td colspan="5" class="text-center py-6" style="color: #99948D;">Данные по номерам отсутствуют</td>
          </tr>
        </tbody>
      </v-table>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { formatApiError } from '@/services/api'

const now = new Date()
const year = ref(now.getFullYear())
const quarter = ref(Math.floor(now.getMonth() / 3) + 1)
const report = ref(null)
const loading = ref(false)
const errorMsg = ref('')

const quarters = [
  { value: 1, title: '1 квартал (Янв — Мар)' },
  { value: 2, title: '2 квартал (Апр — Июн)' },
  { value: 3, title: '3 квартал (Июл — Сен)' },
  { value: 4, title: '4 квартал (Окт — Дек)' },
]

async function loadReport() {
  errorMsg.value = ''
  loading.value = true
  try {
    const res = await api.get('/api/reports/quarterly/', {
      params: { year: year.value, quarter: quarter.value },
    })
    report.value = res.data
  } catch (err) {
    errorMsg.value = formatApiError(err)
  } finally {
    loading.value = false
  }
}

function printReport() {
  window.print()
}

onMounted(loadReport)
</script>