<template>
  <v-container class="py-6" style="max-width: 1200px">
    <PageHeader title="Аналитика" subtitle="Запросы из задания варианта 2" />

    <v-card>
      <v-tabs v-model="tab" color="primary" show-arrows>
        <v-tab value="q1">1. Книги читателя</v-tab>
        <v-tab value="q2">2. Более месяца</v-tab>
        <v-tab value="q3">3. Редкие книги</v-tab>
        <v-tab value="q4">4. Младше N лет</v-tab>
        <v-tab value="q5">5. Образование</v-tab>
      </v-tabs>
      <v-divider />

      <v-window v-model="tab">
        <!-- 1. GET /api/readers/{id}/books/ -->
        <v-window-item value="q1">
          <v-card-text>
            <div class="text-subtitle-1 mb-3">Какие книги закреплены за заданным читателем?</div>
            <v-autocomplete v-model="q1.reader" :items="readerItems" label="Читатель" style="max-width: 520px" @update:model-value="runQ1" />
            <v-table v-if="q1.result" density="comfortable">
              <thead><tr><th>Книга</th><th>Шифр</th><th>Инв. номер</th><th>Зал</th><th>Выдана</th></tr></thead>
              <tbody>
                <tr v-for="loan in q1.result" :key="loan.id">
                  <td>{{ loan.book.title }}</td>
                  <td>{{ loan.book.cipher }}</td>
                  <td>{{ loan.inventory_number }}</td>
                  <td>{{ loan.room }}</td>
                  <td>{{ formatDate(loan.loan_date) }}</td>
                </tr>
                <tr v-if="!q1.result.length"><td colspan="5" class="text-medium-emphasis">За читателем книги не закреплены</td></tr>
              </tbody>
            </v-table>
          </v-card-text>
        </v-window-item>

        <!-- 2. GET /api/analytics/overdue-readers/ -->
        <v-window-item value="q2">
          <v-card-text>
            <div class="text-subtitle-1">Кто из читателей взял книгу более месяца тому назад?</div>
            <div v-if="q2" class="text-body-2 text-medium-emphasis mb-3">
              Книги выданы раньше {{ formatDate(q2.border_date) }} и не возвращены. Читателей: <b>{{ q2.count }}</b>
            </div>
            <ReadersWithLoans v-if="q2" :readers="q2.readers" />
          </v-card-text>
        </v-window-item>

        <!-- 3. GET /api/analytics/rare-book-readers/?max_copies=N -->
        <v-window-item value="q3">
          <v-card-text>
            <div class="text-subtitle-1 mb-3">За кем из читателей закреплены книги, количество экземпляров которых в библиотеке не превышает N?</div>
            <div class="d-flex ga-3 align-center mb-2">
              <v-text-field v-model.number="q3.max" type="number" min="0" label="N экземпляров" style="max-width: 180px" hide-details />
              <v-btn color="primary" @click="runQ3">Показать</v-btn>
              <span v-if="q3.result" class="text-body-2">Читателей: <b>{{ q3.result.count }}</b></span>
            </div>
            <ReadersWithLoans v-if="q3.result" :readers="q3.result.readers" />
          </v-card-text>
        </v-window-item>

        <!-- 4. GET /api/analytics/young-readers/?age=N -->
        <v-window-item value="q4">
          <v-card-text>
            <div class="text-subtitle-1 mb-3">Сколько в библиотеке читателей младше N лет?</div>
            <div class="d-flex ga-3 align-center">
              <v-text-field v-model.number="q4.age" type="number" min="1" label="Возраст, лет" style="max-width: 180px" hide-details />
              <v-btn color="primary" @click="runQ4">Посчитать</v-btn>
            </div>
            <div v-if="q4.result" class="mt-6">
              <div class="text-h3 font-weight-bold text-primary">{{ q4.result.count }}</div>
              <div class="text-body-2 text-medium-emphasis">активных читателей младше {{ q4.result.age }} лет</div>
            </div>
          </v-card-text>
        </v-window-item>

        <!-- 5. GET /api/analytics/education/ -->
        <v-window-item value="q5">
          <v-card-text v-if="q5">
            <div class="text-subtitle-1 mb-1">Процент читателей с начальным, средним, высшим образованием и с учёной степенью</div>
            <div class="text-body-2 text-medium-emphasis mb-4">Всего активных читателей: {{ q5.total }}</div>
            <div v-for="row in educationRows" :key="row.key" class="mb-4" style="max-width: 640px">
              <div class="d-flex justify-space-between text-body-2 mb-1">
                <span>{{ row.title }}</span>
                <span><b>{{ q5.percent[row.key] }}%</b> ({{ q5.count[row.key] }} чел.)</span>
              </div>
              <v-progress-linear :model-value="q5.percent[row.key]" :color="row.color" height="10" rounded />
            </div>
            <div class="text-caption text-medium-emphasis">
              Учёная степень — отдельный признак, поэтому её процент не входит в сумму 100 %.
            </div>
          </v-card-text>
        </v-window-item>
      </v-window>
    </v-card>
  </v-container>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import ReadersWithLoans from '@/components/ReadersWithLoans.vue'
import http from '@/api/http'
import { useNotifyStore } from '@/stores/notify'
import { formatDate } from '@/utils/format'

const notify = useNotifyStore()
const tab = ref('q1')
const readers = ref([])

const readerItems = computed(() => readers.value.map((r) => ({ value: r.id, title: `${r.full_name} — билет ${r.ticket_number}` })))

const q1 = reactive({ reader: null, result: null })
const q2 = ref(null)
const q3 = reactive({ max: 2, result: null })
const q4 = reactive({ age: 20, result: null })
const q5 = ref(null)

const educationRows = [
  { key: 'primary', title: 'Начальное образование', color: 'info' },
  { key: 'secondary', title: 'Среднее образование', color: 'primary' },
  { key: 'higher', title: 'Высшее образование', color: 'success' },
  { key: 'academic_degree', title: 'Учёная степень', color: 'secondary' },
]

async function get(url, params) {
  try {
    return (await http.get(url, { params })).data
  } catch (e) {
    notify.error(e)
    return null
  }
}

async function runQ1() {
  q1.result = q1.reader ? await get(`/api/readers/${q1.reader}/books/`) : null
}
async function runQ3() {
  q3.result = await get('/api/analytics/rare-book-readers/', { max_copies: q3.max })
}
async function runQ4() {
  q4.result = await get('/api/analytics/young-readers/', { age: q4.age })
}

onMounted(async () => {
  const [r, overdue, education] = await Promise.all([
    get('/api/readers/', { status: 'active' }),
    get('/api/analytics/overdue-readers/'),
    get('/api/analytics/education/'),
  ])
  readers.value = r || []
  q2.value = overdue
  q5.value = education
  runQ3()
  runQ4()
})
</script>
