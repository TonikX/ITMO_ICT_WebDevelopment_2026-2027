<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api'
import { getApiError } from '../utils/apiErrors'

const now = new Date() // текущая дата

// выбранный период
const year = ref(now.getFullYear())
const month = ref(now.getMonth() + 1)

// полученный отчёт
const report = ref(null)

// 0 означает отображение всех залов
const selectedRoom = ref(0)

// состояния интерфейса
const loading = ref(false)
const error = ref('')

// варианты выбора месяца
const months = [
  { title: 'Январь', value: 1 },
  { title: 'Февраль', value: 2 },
  { title: 'Март', value: 3 },
  { title: 'Апрель', value: 4 },
  { title: 'Май', value: 5 },
  { title: 'Июнь', value: 6 },
  { title: 'Июль', value: 7 },
  { title: 'Август', value: 8 },
  { title: 'Сентябрь', value: 9 },
  { title: 'Октябрь', value: 10 },
  { title: 'Ноябрь', value: 11 },
  { title: 'Декабрь', value: 12 },
]

// заголовки таблицы ежедневной статистики
const dailyHeaders = [
  { title: 'Дата', key: 'date' },
  { title: 'Экземпляров книг', key: 'books' },
  { title: 'Читателей', key: 'readers' },
]

// заголовки таблицы новых читателей
const registrationHeaders = [
  { title: 'Номер зала', key: 'room_number' },
  { title: 'Название зала', key: 'room_name' },
  { title: 'Записано читателей', key: 'count' },
]

// массив для выбора зала для фильтрации
const roomOptions = computed(() => {
  const rooms = report.value?.new_readers.rooms ?? []

  return [
    { title: 'Все залы', id: 0 },
    ...rooms.map(room => ({
      title: room.room_name,
      id: room.room_id,
    })),
  ]
})

// данные ежедневной статистики
const dailyRows = computed(() => {
  if (!report.value) return []

  return report.value.daily_statistics.map(day => {
    // выбраны все залы (0)
    if (selectedRoom.value === 0) {
      return {
        date: day.date,
        books: day.total_books,
        readers: day.total_readers,
      }
    }

    // выбран конкретный зал
    const room = day.rooms.find(
      item => item.room_id === selectedRoom.value
    )

    return {
      date: day.date,
      books: room?.books_count ?? 0,
      readers: room?.readers_count ?? 0,
    }
  })
})

// формирование отчёта
async function loadReport() {
  error.value = ''

  const selectedYear = Number(year.value)
  const selectedMonth = Number(month.value)

  if (
    !Number.isInteger(selectedYear) ||
    selectedYear < 1 ||
    selectedYear > now.getFullYear()
  ) {
    error.value = 'Укажите корректный год'
    return
  }

  if (
    !Number.isInteger(selectedMonth) ||
    selectedMonth < 1 ||
    selectedMonth > 12
  ) {
    error.value = 'Укажите корректный месяц'
    return
  }

  loading.value = true
  report.value = null

  try {
    const response = await api.get(
      'api/reports/monthly/',
      {
        params: {
          year: selectedYear,
          month: selectedMonth,
        },
      }
    )

    report.value = response.data
    selectedRoom.value = 0
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    loading.value = false
  }
}

onMounted(loadReport)
</script>


<template>
  <v-container fluid>
    <h1 class="mb-4">Месячные отчёты</h1>

    <v-alert
      v-if="error"
      type="error"
      class="mb-4"
      style="white-space: pre-line"
    >
      {{ error }}
    </v-alert>

    <!-- Выбор периода -->
    <v-card class="mb-6">
      <v-card-title>Формирование отчёта</v-card-title>

      <v-card-text>
        <v-form @submit.prevent="loadReport">
          <v-row align="center">
            <v-col cols="12" md="4">
              <v-text-field
                v-model="year"
                label="Год"
                type="number"
                min="1"
                :max="now.getFullYear()"
                variant="outlined"
                hide-details
                :disabled="loading"
              />
            </v-col>

            <v-col cols="12" md="4">
              <v-select
                v-model="month"
                :items="months"
                label="Месяц"
                variant="outlined"
                hide-details
                :disabled="loading"
              />
            </v-col>

            <v-col cols="12" md="4">
              <v-btn
                type="submit"
                color="primary"
                prepend-icon="mdi-file-document"
                :loading="loading"
                block
              >
                Сформировать отчёт
              </v-btn>
            </v-col>
          </v-row>
        </v-form>
      </v-card-text>
    </v-card>

    <v-progress-linear
      v-if="loading"
      indeterminate
      color="primary"
      class="mb-4"
    />

    <!-- Результат -->
    <template v-if="report">
      <h2 class="mb-4">
        Отчёт за
        {{ months[report.month - 1].title }}
        {{ report.year }}
      </h2>

      <!-- Общие показатели -->
      <v-row class="mb-4">
        <v-col cols="12" sm="4">
          <v-card class="pa-4">
            <v-card-subtitle>
              Записано читателей за месяц
            </v-card-subtitle>

            <v-card-title class="text-h4">
              {{ report.new_readers.total }}
            </v-card-title>
          </v-card>
        </v-col>

        <v-col cols="12" sm="4">
          <v-card class="pa-4">
            <v-card-subtitle>
              Дней в отчёте
            </v-card-subtitle>

            <v-card-title class="text-h4">
              {{ report.daily_statistics.length }}
            </v-card-title>
          </v-card>
        </v-col>

        <v-col cols="12" sm="4">
          <v-card class="pa-4">
            <v-card-subtitle>
              Читальных залов
            </v-card-subtitle>

            <v-card-title class="text-h4">
              {{ report.new_readers.rooms.length }}
            </v-card-title>
          </v-card>
        </v-col>
      </v-row>

      <!-- Ежедневная статистика -->
      <v-card class="mb-6">
        <v-card-title>
          Ежедневная статистика
        </v-card-title>

        <v-card-text>
          <v-select
            v-model="selectedRoom"
            :items="roomOptions"
            item-title="title"
            item-value="id"
            label="Читальный зал"
            variant="outlined"
          />

          <v-data-table
            :headers="dailyHeaders"
            :items="dailyRows"
            :items-per-page="31"
            no-data-text="Нет данных"
          />
        </v-card-text>
      </v-card>

      <!-- Новые читатели по залам -->
      <v-card>
        <v-card-title>
          Записанные за месяц читатели по залам
        </v-card-title>

        <v-data-table
          :headers="registrationHeaders"
          :items="report.new_readers.rooms"
          :items-per-page="10"
          no-data-text="Нет данных"
        />
      </v-card>
    </template>
  </v-container>
</template>
