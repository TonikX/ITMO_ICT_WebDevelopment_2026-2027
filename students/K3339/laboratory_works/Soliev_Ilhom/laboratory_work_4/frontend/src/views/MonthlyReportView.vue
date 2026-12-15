<template>
  <v-container max-width="1100">
    <div class="d-flex align-center ga-4 mb-4 no-print flex-wrap">
      <v-text-field v-model="month" label="Месяц" type="month" hide-details style="max-width: 220px" />
      <v-btn color="primary" :loading="loading" @click="load">Сформировать</v-btn>
      <v-spacer />
      <v-btn variant="tonal" prepend-icon="mdi-printer" :disabled="!report" @click="print">Печать</v-btn>
    </div>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <template v-if="report">
      <h2 class="text-h5 mb-1">Отчёт о работе птицефабрики за {{ monthTitle }}</h2>
      <p class="text-medium-emphasis mb-4">
        Период {{ formatDate(report.date_from) }} — {{ formatDate(report.date_to) }}. Число кур — на последний день
        месяца, яйца относятся к цеху, где курица была в день сбора.
      </p>

      <v-row class="mb-2">
        <v-col cols="12" sm="4">
          <v-card color="primary" variant="tonal">
            <v-card-text>
              <div class="text-caption">Кур на конец месяца</div>
              <div class="text-h4">{{ formatNumber(report.totals.chicken_count) }}</div>
            </v-card-text>
          </v-card>
        </v-col>
        <v-col cols="12" sm="4">
          <v-card color="secondary" variant="tonal">
            <v-card-text>
              <div class="text-caption">Яиц за месяц</div>
              <div class="text-h4">{{ formatNumber(report.totals.eggs_count) }}</div>
            </v-card-text>
          </v-card>
        </v-col>
        <v-col cols="12" sm="4">
          <v-card variant="tonal">
            <v-card-text>
              <div class="text-caption">Яиц на курицу</div>
              <div class="text-h4">{{ perChicken(report.totals.eggs_count, report.totals.chicken_count) }}</div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <v-card v-for="workshop in report.workshops" :key="workshop.workshop_id" class="mb-4">
        <v-card-item>
          <v-card-title>Цех {{ workshop.workshop_number }} {{ workshop.name }}</v-card-title>
          <v-card-subtitle>
            Кур {{ formatNumber(workshop.chicken_count) }} · яиц {{ formatNumber(workshop.eggs_count) }}
          </v-card-subtitle>
        </v-card-item>
        <v-table density="compact">
          <thead>
            <tr>
              <th>Порода</th>
              <th class="text-right">Кур на конец месяца</th>
              <th class="text-right">Яиц за месяц</th>
              <th class="text-right">Яиц на курицу</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in workshop.breeds" :key="row.breed_id">
              <td>{{ row.breed_name }}</td>
              <td class="text-right">{{ formatNumber(row.chicken_count) }}</td>
              <td class="text-right">{{ formatNumber(row.eggs_count) }}</td>
              <td class="text-right">{{ formatNumber(row.average_eggs_per_chicken, 2) }}</td>
            </tr>
            <tr v-if="!workshop.breeds.length">
              <td colspan="4" class="text-medium-emphasis">За месяц в цехе не было кур.</td>
            </tr>
          </tbody>
        </v-table>
      </v-card>
    </template>
  </v-container>
</template>

<script>
import { errorText, http } from '@/api/http'
import { formatDate, formatNumber, previousMonth } from '@/utils/format'

export default {
  name: 'MonthlyReportView',
  data() {
    return { month: previousMonth(), report: null, loading: false, error: '' }
  },
  computed: {
    monthTitle() {
      const [year, month] = this.report.month.split('-')
      return new Date(year, month - 1, 1).toLocaleDateString('ru-RU', { month: 'long', year: 'numeric' })
    },
  },
  mounted() {
    this.load()
  },
  methods: {
    formatDate,
    formatNumber,
    perChicken(eggs, chickens) {
      return chickens ? formatNumber(eggs / chickens, 2) : '—'
    },
    async load() {
      this.loading = true
      this.error = ''
      try {
        this.report = (await http.get('/api/analytics/monthly-report/', { params: { month: this.month } })).data
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.loading = false
      }
    },
    print() {
      window.print()
    },
  },
}
</script>
