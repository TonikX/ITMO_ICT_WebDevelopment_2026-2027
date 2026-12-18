<template>
  <v-container>
    <h1 class="mb-5">Отчёты</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <!-- Параметры отчёта -->
    <v-card class="pa-6 mb-5">
      <h2 class="mb-4">Квартальный отчёт</h2>

      <v-form @submit.prevent="loadReport" :disabled="loading">
        <v-row>
          <v-col cols="12" md="4">
            <v-text-field
              v-model.number="year"
              label="Год"
              type="number"
              variant="outlined"
            />
          </v-col>

          <v-col cols="12" md="4">
            <v-select
              v-model="quarter"
              :items="quarters"
              item-title="name"
              item-value="id"
              label="Квартал"
              variant="outlined"
            />
          </v-col>

          <v-col cols="12" md="4">
            <v-text-field
              v-model="asOf"
              label="Дата расчёта (необязательно)"
              type="date"
              variant="outlined"
            />
          </v-col>
        </v-row>

        <v-btn
          type="submit"
          color="primary"
          :loading="loading"
        >
          Сформировать отчёт
        </v-btn>
      </v-form>
    </v-card>

    <!-- Результаты отчёта -->
    <template v-if="report">
      <h2 class="mb-2">
        Отчёт за {{ report.quarter }} квартал {{ report.year }} года
      </h2>

      <p class="mb-2">
        Период: {{ report.date_from }} — {{ report.date_to }}
      </p>

      <p class="mb-4">
        Расчёт до {{ report.calculation_end_exclusive }}
        (не включая эту дату)
      </p>

      <!-- Общие показатели -->
      <v-row class="mb-4">
        <v-col cols="12" md="6">
          <v-card class="pa-5">
            <h3>Всего номеров</h3>

            <div class="text-h4 mt-4">
              {{ report.total_rooms }}
            </div>
          </v-card>
        </v-col>

        <v-col cols="12" md="6">
          <v-card class="pa-5">
            <h3>Общий доход</h3>

            <div class="text-h4 text-success mt-4">
              {{ report.total_income }}
            </div>
          </v-card>
        </v-col>
      </v-row>

      <!-- Статистика по номерам -->
      <v-card class="pa-5 mb-5">
        <h2 class="mb-4">Статистика по номерам</h2>

        <v-table>
          <thead>
            <tr>
              <th>Номер</th>
              <th>Этаж</th>
              <th>Тип номера</th>
              <th>Количество клиентов</th>
              <th>Дней проживания</th>
              <th>Цена за сутки</th>
              <th>Доход</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="room in report.rooms" :key="room.room">
              <td>{{ room.room }}</td>
              <td>{{ room.floor }}</td>
              <td>{{ room.room_type }}</td>
              <td>{{ room.clients_count }}</td>
              <td>{{ room.occupied_days }}</td>
              <td>{{ room.price_per_day }}</td>
              <td>{{ room.income }}</td>
            </tr>

            <tr v-if="report.rooms.length === 0">
              <td colspan="7">Нет данных</td>
            </tr>
          </tbody>
        </v-table>
      </v-card>

      <!-- Статистика по этажам -->
      <v-card class="pa-5">
        <h2 class="mb-4">Количество номеров по этажам</h2>

        <v-table>
          <thead>
            <tr>
              <th>Этаж</th>
              <th>Количество номеров</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="floor in report.floors" :key="floor.floor">
              <td>{{ floor.floor }}</td>
              <td>{{ floor.rooms_count }}</td>
            </tr>
          </tbody>
        </v-table>
      </v-card>
    </template>
  </v-container>
</template>

<script>
import api from '../services/api'

export default {
  data() {
    const today = new Date()

    return {
      year: today.getFullYear(),
      quarter: Math.floor(today.getMonth() / 3) + 1,
      asOf: '',

      quarters: [
        { id: 1, name: 'I квартал' },
        { id: 2, name: 'II квартал' },
        { id: 3, name: 'III квартал' },
        { id: 4, name: 'IV квартал' },
      ],

      report: null,
      loading: false,
      error: '',
    }
  },

  methods: {
    async loadReport() {
      this.error = ''
      this.report = null

      if (
        !Number.isInteger(this.year) ||
        this.year < 1 ||
        this.year > 9998 ||
        !this.quarter
      ) {
        this.error = 'Укажите корректный год и квартал'
        return
      }

      this.loading = true

      const params = {
        year: this.year,
        quarter: this.quarter,
      }

      if (this.asOf) {
        params.as_of = this.asOf
      }

      try {
        const response = await api.get(
          '/api/reports/quarterly/',
          { params }
        )

        this.report = response.data
      } catch (error) {
        const data = error.response?.data

        this.error = data
          ? Object.values(data).flat().join(' ')
          : 'Не удалось сформировать отчёт'
      } finally {
        this.loading = false
      }
    },
  },
}
</script>