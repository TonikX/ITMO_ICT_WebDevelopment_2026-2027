<template>
  <div>
    <div class="d-flex align-center mb-4">
      <h1 class="text-h5">Отчёт об объёме работ за квартал</h1>
      <v-spacer />
      <v-btn variant="tonal" @click="print">Печать</v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-row dense class="mb-3">
      <v-col cols="12" md="2">
        <v-select v-model="year" :items="yearOptions" label="Год" density="compact" />
      </v-col>
      <v-col cols="12" md="3">
        <v-select
          v-model="quarter"
          :items="quarterOptions"
          item-title="title"
          item-value="value"
          label="Квартал"
          density="compact"
        />
      </v-col>
      <v-col cols="12" md="3" class="d-flex align-center">
        <v-btn color="primary" :loading="loading" @click="load">Сформировать</v-btn>
      </v-col>
    </v-row>

    <template v-if="report">
      <v-card class="pa-4">
        <v-card-title>
          Отчёт за {{ report.quarter }} квартал {{ report.year }} года
        </v-card-title>
        <v-card-subtitle>
          Период: {{ report.period.from }} — {{ report.period.to }}
        </v-card-subtitle>
        <v-card-text>
          <v-table density="compact">
            <thead>
              <tr>
                <th>Исполнитель</th>
                <th class="text-right">Заявок</th>
                <th class="text-right">Позиций</th>
                <th class="text-right">Объём работ, ₽</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in report.executors" :key="row.executor_pk">
                <td>{{ row.executor_last_name }} {{ row.executor_first_name }}</td>
                <td class="text-right">{{ row.orders_count }}</td>
                <td class="text-right">{{ row.items_count }}</td>
                <td class="text-right">{{ money(row.total_amount) }}</td>
              </tr>
              <tr v-if="!report.executors.length">
                <td colspan="4" class="text-center text-medium-emphasis py-4">
                  Выполненных работ за квартал нет
                </td>
              </tr>
            </tbody>
            <tfoot>
              <tr>
                <td colspan="3" class="text-right font-weight-bold">Итого:</td>
                <td class="text-right font-weight-bold">{{ money(report.total_amount) }}</td>
              </tr>
            </tfoot>
          </v-table>
        </v-card-text>
      </v-card>
    </template>
  </div>
</template>

<script>
import api from '@/api'
import { currentQuarter, currentYear, errorText, money } from '@/format'

export default {
  name: 'ReportView',
  data() {
    const year = currentYear()
    return {
      year,
      quarter: currentQuarter(),
      yearOptions: [year - 2, year - 1, year],
      quarterOptions: [
        { value: 1, title: '1 квартал' },
        { value: 2, title: '2 квартал' },
        { value: 3, title: '3 квартал' },
        { value: 4, title: '4 квартал' },
      ],
      report: null,
      loading: false,
      error: '',
    }
  },
  mounted() {
    this.load()
  },
  methods: {
    money,
    print() {
      window.print()
    },
    async load() {
      this.loading = true
      this.error = ''
      try {
        const { data } = await api.get('/api/analytics/quarterly-report/', {
          params: { year: this.year, quarter: this.quarter },
        })
        this.report = data
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.loading = false
      }
    },
  },
}
</script>
