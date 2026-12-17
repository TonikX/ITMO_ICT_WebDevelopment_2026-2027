<template>
  <v-container class="py-6" fluid style="max-width: 1400px">
    <PageHeader title="Отчёт о работе библиотеки за месяц" subtitle="Книги и читатели на каждый день по залам; записавшиеся за месяц">
      <v-select v-model="month" :items="MONTHS" label="Месяц" hide-details density="compact" style="max-width: 180px" />
      <v-text-field v-model.number="year" type="number" label="Год" hide-details density="compact" style="max-width: 120px" />
      <v-btn color="primary" prepend-icon="mdi-refresh" :loading="loading" @click="load">Сформировать</v-btn>
      <v-btn variant="tonal" prepend-icon="mdi-printer" :disabled="!report" @click="print">Печать</v-btn>
    </PageHeader>

    <template v-if="report">
      <!-- Записавшиеся за месяц -->
      <v-row class="mb-2">
        <v-col v-for="r in report.registered.by_room" :key="r.room_id" cols="12" sm="6" md="3">
          <v-card variant="tonal" color="primary">
            <v-card-text>
              <div class="text-body-2">Записались в зал {{ r.room_number }} «{{ r.room }}»</div>
              <div class="text-h4 font-weight-bold">{{ r.count }}</div>
            </v-card-text>
          </v-card>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-card variant="flat" color="primary">
            <v-card-text>
              <div class="text-body-2">Записались в библиотеку за {{ monthTitle }}</div>
              <div class="text-h4 font-weight-bold">{{ report.registered.total }}</div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <!-- Книги и читатели на каждый день -->
      <v-card>
        <v-card-title>Количество книг (экземпляров) и читателей на каждый день</v-card-title>
        <v-table density="compact" fixed-header height="560">
          <thead>
            <tr>
              <th rowspan="2">Дата</th>
              <th v-for="r in rooms" :key="r.room_id" colspan="2" class="text-center">Зал {{ r.room_number }} «{{ r.room }}»</th>
              <th colspan="2" class="text-center">Всего</th>
            </tr>
            <tr>
              <template v-for="r in rooms" :key="`h${r.room_id}`">
                <th class="text-right">книг</th><th class="text-right">читателей</th>
              </template>
              <th class="text-right">книг</th><th class="text-right">читателей</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="day in report.days" :key="day.date">
              <td class="nowrap">{{ formatDate(day.date) }}</td>
              <template v-for="r in day.rooms" :key="r.room_id">
                <td class="text-right">{{ r.books }}</td><td class="text-right">{{ r.readers }}</td>
              </template>
              <td class="text-right font-weight-bold">{{ day.total.books }}</td>
              <td class="text-right font-weight-bold">{{ day.total.readers }}</td>
            </tr>
          </tbody>
        </v-table>
      </v-card>
    </template>
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import http from '@/api/http'
import { useNotifyStore } from '@/stores/notify'
import { MONTHS, formatDate } from '@/utils/format'

const notify = useNotifyStore()
const now = new Date()
const year = ref(now.getFullYear())
const month = ref(now.getMonth() + 1)
const report = ref(null)
const loading = ref(false)

const rooms = computed(() => report.value?.days[0]?.rooms || [])
const monthTitle = computed(() => {
  const m = MONTHS.find((x) => x.value === report.value?.month)?.title.toLowerCase()
  return `${m} ${report.value?.year}`
})

// GET /api/reports/monthly/?year=&month=
async function load() {
  loading.value = true
  try {
    report.value = (await http.get('/api/reports/monthly/', { params: { year: year.value, month: month.value } })).data
  } catch (e) {
    notify.error(e)
  } finally {
    loading.value = false
  }
}

function print() {
  window.print()
}

onMounted(load)
</script>
