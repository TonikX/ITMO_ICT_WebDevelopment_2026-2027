<template>
  <div>
    <h1 class="text-h5 mb-4">Выполненные работы</h1>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-row dense class="mb-3">
      <v-col cols="12" md="3">
        <v-text-field v-model="dateFrom" label="С даты" type="date" density="compact" />
      </v-col>
      <v-col cols="12" md="3">
        <v-text-field v-model="dateTo" label="По дату" type="date" density="compact" />
      </v-col>
      <v-col cols="12" md="3" class="d-flex align-center">
        <v-btn color="primary" :loading="loading" @click="load">Показать</v-btn>
      </v-col>
    </v-row>

    <v-table>
      <thead>
        <tr>
          <th>Дата оплаты</th>
          <th>Заказчик</th>
          <th>Код услуги</th>
          <th>Услуга</th>
          <th>Исполнитель</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(work, index) in works" :key="index">
          <td>{{ work.paid_date }}</td>
          <td>{{ work.client }}</td>
          <td>{{ work.service_code }}</td>
          <td>{{ work.service_name }}</td>
          <td>{{ work.executor_last_name }}</td>
        </tr>
        <tr v-if="!works.length">
          <td colspan="5" class="text-center text-medium-emphasis py-4">Работ нет</td>
        </tr>
      </tbody>
    </v-table>
    <div class="mt-2 text-caption">Всего записей: {{ works.length }}</div>
  </div>
</template>

<script>
import api from '@/api'
import { errorText } from '@/format'

export default {
  name: 'CompletedWorksView',
  data() {
    return { works: [], dateFrom: '', dateTo: '', loading: false, error: '' }
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      this.loading = true
      this.error = ''
      try {
        const params = {}
        if (this.dateFrom) params.date_from = this.dateFrom
        if (this.dateTo) params.date_to = this.dateTo
        const { data } = await api.get('/api/analytics/completed-works/', { params })
        this.works = data.results
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.loading = false
      }
    },
  },
}
</script>
