<template>
  <v-container>
    <h1 class="text-h5 mb-4">Отчёты</h1>

    <v-alert v-if="error" type="error" :text="error" class="mb-4" />

    <v-card title="Свободные номера сейчас" class="mb-6">
      <v-card-text>
        <v-btn color="primary" variant="tonal" :disabled="freeLoading" @click="fetchFreeRooms">
          Обновить
        </v-btn>
        <p v-if="freeData" class="text-h4 mt-4">
          {{ freeData.free_rooms_count }}
        </p>
        <v-table v-if="freeData && freeData.free_rooms.length" density="compact" class="mt-2">
          <thead>
            <tr>
              <th>Номер</th>
              <th>Тип</th>
              <th>Этаж</th>
              <th>Телефон</th>
              <th>Цена за сутки</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="room in freeData.free_rooms" :key="room.id">
              <td>{{ room.room_number }}</td>
              <td>{{ capacityTitles[room.capacity] }}</td>
              <td>{{ room.floor }}</td>
              <td>{{ room.phone_number }}</td>
              <td>{{ formatMoney(room.price_per_night) }}</td>
            </tr>
          </tbody>
        </v-table>
        <p v-else-if="freeData" class="mt-2">Свободных номеров нет.</p>
      </v-card-text>
    </v-card>

    <v-card title="Отчёт о работе гостиницы за квартал">
      <v-card-text>
        <div class="d-flex mb-4">
          <v-select
            v-model="reportForm.year"
            :items="yearItems"
            label="Год"
            density="compact"
            max-width="160px"
            class="mr-4"
          />
          <v-select
            v-model="reportForm.quarter"
            :items="quarterItems"
            item-title="title"
            item-value="value"
            label="Квартал"
            density="compact"
            max-width="200px"
          />
          <v-btn
            color="primary"
            variant="tonal"
            class="ml-4"
            :disabled="reportLoading"
            @click="runReport"
          >
            Сформировать
          </v-btn>
        </div>

        <v-alert v-if="reportError" type="error" :text="reportError" />
        <template v-if="report">
          <p class="mb-4">
            Период: {{ formatDate(report.period.from) }} —
            {{ formatDate(report.period.to) }}
          </p>

          <h3 class="text-h6">Клиенты по номерам</h3>
          <v-table density="compact" class="mb-4">
            <thead>
              <tr>
                <th>Номер</th>
                <th>Этаж</th>
                <th>Число клиентов</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in report.clients_per_room" :key="row.room_number">
                <td>{{ row.room_number }}</td>
                <td>{{ row.floor }}</td>
                <td>{{ row.clients_count }}</td>
              </tr>
            </tbody>
          </v-table>

          <h3 class="text-h6">Номера по этажам</h3>
          <v-table density="compact" class="mb-4">
            <thead>
              <tr>
                <th>Этаж</th>
                <th>Число номеров</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in report.rooms_per_floor" :key="row.floor">
                <td>{{ row.floor }}</td>
                <td>{{ row.rooms_count }}</td>
              </tr>
            </tbody>
          </v-table>

          <h3 class="text-h6">Доход по номерам</h3>
          <v-table density="compact" class="mb-4">
            <thead>
              <tr>
                <th>Номер</th>
                <th>Цена за сутки</th>
                <th>Ночей</th>
                <th>Доход</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in report.income_per_room" :key="row.room_number">
                <td>{{ row.room_number }}</td>
                <td>{{ formatMoney(row.price_per_night) }}</td>
                <td>{{ row.nights }}</td>
                <td>{{ formatMoney(row.income) }}</td>
              </tr>
            </tbody>
          </v-table>

          <p class="text-h5">
            Суммарный доход гостиницы:
            {{ formatMoney(report.total_income) }}
          </p>
        </template>
      </v-card-text>
    </v-card>
  </v-container>
</template>

<script>
import http from '@/api/http'
import { errorText } from '@/api/errors'

export default {
  name: 'ReportsView',
  data() {
    const now = new Date()
    return {
      freeData: null,
      freeLoading: false,
      reportForm: {
        year: now.getFullYear(),
        quarter: Math.floor(now.getMonth() / 3) + 1
      },
      report: null,
      reportError: '',
      reportLoading: false,
      error: ''
    }
  },
  computed: {
    capacityTitles() {
      return { 1: 'одноместный', 2: 'двухместный', 3: 'трёхместный' }
    },
    yearItems() {
      const current = new Date().getFullYear()
      const years = []
      for (let y = current - 2; y <= current + 1; y++) {
        years.push(y)
      }
      return years
    },
    quarterItems() {
      return [
        { title: 'I квартал', value: 1 },
        { title: 'II квартал', value: 2 },
        { title: 'III квартал', value: 3 },
        { title: 'IV квартал', value: 4 }
      ]
    }
  },
  methods: {
    formatDate(value) {
      return value ? value.split('-').reverse().join('.') : '—'
    },
    formatMoney(value) {
      return `${Number(value).toLocaleString('ru-RU')} ₽`
    },
    async fetchFreeRooms() {
      if (this.freeLoading) return
      this.freeLoading = true
      this.error = ''
      try {
        const response = await http.get('/api/queries/free-rooms/')
        this.freeData = response.data
      } catch (e) {
        this.error = errorText(e)
      } finally {
        this.freeLoading = false
      }
    },
    async runReport() {
      if (this.reportLoading) return
      this.reportLoading = true
      this.report = null
      this.reportError = ''
      try {
        const response = await http.get('/api/reports/quarterly/', {
          params: {
            year: this.reportForm.year,
            quarter: this.reportForm.quarter
          }
        })
        this.report = response.data
      } catch (e) {
        this.reportError = errorText(e)
      } finally {
        this.reportLoading = false
      }
    }
  },
  mounted() {
    this.fetchFreeRooms()
  }
}
</script>
