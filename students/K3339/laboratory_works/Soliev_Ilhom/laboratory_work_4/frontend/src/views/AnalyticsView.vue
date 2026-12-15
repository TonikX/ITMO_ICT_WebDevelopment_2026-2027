<template>
  <v-container fluid>
    <v-card>
      <v-tabs v-model="tab" color="primary" show-arrows>
        <v-tab value="eggs">Яйца по курам</v-tab>
        <v-tab value="top">Лучший цех по породе</v-tab>
        <v-tab value="workers">Яйца на работника</v-tab>
        <v-tab value="counts">Породы по цехам</v-tab>
        <v-tab value="compare">Сравнение пород</v-tab>
      </v-tabs>
      <v-divider />

      <v-window v-model="tab">
        <!-- Число яиц от каждой курицы с фильтрами по породе, весу и возрасту -->
        <v-window-item value="eggs">
          <v-card-text>
            <v-row dense>
              <v-col cols="12" sm="4" md="2"><v-text-field v-model="eggs.month" label="Месяц" type="month" /></v-col>
              <v-col cols="12" sm="4" md="2">
                <v-select v-model="eggs.breed_id" :items="breedItems" label="Порода" clearable />
              </v-col>
              <v-col cols="6" sm="4" md="2"><v-text-field v-model="eggs.weight_min" label="Вес от, г" type="number" /></v-col>
              <v-col cols="6" sm="4" md="2"><v-text-field v-model="eggs.weight_max" label="Вес до, г" type="number" /></v-col>
              <v-col cols="6" sm="4" md="2"><v-text-field v-model="eggs.age_min" label="Возраст от, лет" type="number" /></v-col>
              <v-col cols="6" sm="4" md="2"><v-text-field v-model="eggs.age_max" label="Возраст до, лет" type="number" /></v-col>
            </v-row>
            <v-btn color="primary" :loading="loading === 'eggs'" @click="loadEggs">Показать</v-btn>
          </v-card-text>
          <template v-if="results.eggs">
            <v-card-subtitle>
              {{ results.eggs.month }}: кур {{ results.eggs.results.length }}, яиц {{ sum(results.eggs.results, 'eggs_count') }}
            </v-card-subtitle>
            <v-data-table :headers="eggHeaders" :items="results.eggs.results" items-per-page="25">
              <template #item.chicken_id="{ item }">
                <router-link :to="{ name: 'chicken', params: { id: item.chicken_id } }">#{{ item.chicken_id }}</router-link>
              </template>
              <template #item.weight_grams="{ item }">{{ item.weight_grams ? `${formatNumber(item.weight_grams)} г` : '—' }}</template>
            </v-data-table>
          </template>
        </v-window-item>

        <!-- Цех с наибольшим числом кур выбранной породы -->
        <v-window-item value="top">
          <v-card-text>
            <v-row dense align="center">
              <v-col cols="12" sm="6" md="4">
                <v-select v-model="top.breed_id" :items="breedItems" label="Порода" />
              </v-col>
              <v-col>
                <v-btn color="primary" :disabled="!top.breed_id" :loading="loading === 'top'" @click="loadTop">Найти</v-btn>
              </v-col>
            </v-row>
            <template v-if="results.top">
              <v-alert v-if="!results.top.workshops.length" type="info" variant="tonal">
                Кур породы «{{ results.top.breed.name }}» сейчас нет в клетках.
              </v-alert>
              <v-row v-else>
                <v-col v-for="workshop in results.top.workshops" :key="workshop.workshop_id" cols="12" sm="6" md="4">
                  <v-card color="primary" variant="tonal">
                    <v-card-item prepend-icon="mdi-trophy">
                      <v-card-title>Цех {{ workshop.workshop_number }} {{ workshop.name }}</v-card-title>
                      <v-card-subtitle>{{ results.top.breed.name }}: {{ workshop.chicken_count }} кур</v-card-subtitle>
                    </v-card-item>
                  </v-card>
                </v-col>
              </v-row>
            </template>
          </v-card-text>
        </v-window-item>

        <!-- Среднее число яиц в день на каждого работника -->
        <v-window-item value="workers">
          <v-card-text>
            <v-row dense align="center">
              <v-col cols="6" md="3"><v-text-field v-model="workers.date_from" label="С" type="date" /></v-col>
              <v-col cols="6" md="3"><v-text-field v-model="workers.date_to" label="По" type="date" /></v-col>
              <v-col><v-btn color="primary" :loading="loading === 'workers'" @click="loadWorkers">Показать</v-btn></v-col>
            </v-row>
            <p class="text-caption text-medium-emphasis">
              Яйца клетки делятся поровну между работниками, закреплёнными за ней в день сбора; сумма делится на
              число дней, когда работник был закреплён хотя бы за одной клеткой.
            </p>
          </v-card-text>
          <v-data-table
            v-if="results.workers"
            :headers="workerHeaders"
            :items="results.workers.results"
            items-per-page="25"
            :sort-by="[{ key: 'average_eggs_per_day', order: 'desc' }]"
          >
            <template #item.full_name="{ item }">
              <router-link :to="{ name: 'employee', params: { id: item.employee_id } }">{{ item.full_name }}</router-link>
            </template>
            <template #item.allocated_eggs="{ item }">{{ formatNumber(item.allocated_eggs, 2) }}</template>
            <template #item.average_eggs_per_day="{ item }">
              <strong>{{ formatNumber(item.average_eggs_per_day, 2) }}</strong>
            </template>
          </v-data-table>
        </v-window-item>

        <!-- Число кур каждой породы в каждом цехе -->
        <v-window-item value="counts">
          <v-card-text class="text-medium-emphasis">Куры, сидящие в клетках сегодня.</v-card-text>
          <v-progress-linear v-if="loading === 'counts'" indeterminate />
          <v-table v-if="results.counts">
            <thead>
              <tr>
                <th>Цех</th>
                <th v-for="breed in countBreeds" :key="breed.id" class="text-right">{{ breed.name }}</th>
                <th class="text-right">Всего</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="workshop in countWorkshops" :key="workshop.id">
                <td>Цех {{ workshop.number }} {{ workshop.name }}</td>
                <td v-for="breed in countBreeds" :key="breed.id" class="text-right">
                  {{ countCell(workshop.id, breed.id) || '—' }}
                </td>
                <td class="text-right font-weight-medium">{{ countCell(workshop.id) }}</td>
              </tr>
              <tr v-if="!results.counts.length"><td class="text-medium-emphasis">Данных нет.</td></tr>
            </tbody>
          </v-table>
        </v-window-item>

        <!-- Средний вес и яйценоскость породы в сравнении со средними по фабрике -->
        <v-window-item value="compare">
          <v-card-text>
            <v-row dense align="center">
              <v-col cols="12" sm="4" md="3"><v-text-field v-model="compare.month" label="Месяц" type="month" /></v-col>
              <v-col><v-btn color="primary" :loading="loading === 'compare'" @click="loadCompare">Показать</v-btn></v-col>
            </v-row>
          </v-card-text>
          <v-data-table v-if="results.compare" :headers="compareHeaders" :items="results.compare.results" items-per-page="25">
            <template #item.actual_eggs_per_chicken="{ item }">{{ formatNumber(item.actual_eggs_per_chicken, 2) }}</template>
            <template #item.farm_average_eggs_per_chicken="{ item }">{{ formatNumber(item.farm_average_eggs_per_chicken, 2) }}</template>
            <template #item.egg_indicator_difference="{ item }">
              <span :class="diffClass(item.egg_indicator_difference)">{{ signed(item.egg_indicator_difference) }}</span>
            </template>
            <template #item.actual_average_weight_grams="{ item }">{{ formatNumber(item.actual_average_weight_grams) }}</template>
            <template #item.breed_average_weight_grams="{ item }">{{ formatNumber(item.breed_average_weight_grams) }}</template>
            <template #item.farm_average_weight_grams="{ item }">{{ formatNumber(item.farm_average_weight_grams) }}</template>
            <template #item.weight_indicator_difference_grams="{ item }">
              <span :class="diffClass(item.weight_indicator_difference_grams)">
                {{ signed(item.weight_indicator_difference_grams) }}
              </span>
            </template>
          </v-data-table>
        </v-window-item>
      </v-window>
      <v-alert v-if="error" type="error" variant="tonal" class="ma-4">{{ error }}</v-alert>
    </v-card>
  </v-container>
</template>

<script>
import { errorText, fetchAll, http } from '@/api/http'
import { formatNumber, previousMonth, today } from '@/utils/format'

const monthStart = () => `${today().slice(0, 7)}-01`

export default {
  name: 'AnalyticsView',
  data() {
    return {
      tab: 'eggs',
      breeds: [],
      loading: '',
      error: '',
      eggs: { month: previousMonth(), breed_id: null, weight_min: '', weight_max: '', age_min: '', age_max: '' },
      top: { breed_id: null },
      workers: { date_from: monthStart(), date_to: today() },
      compare: { month: previousMonth() },
      results: { eggs: null, top: null, workers: null, counts: null, compare: null },
      eggHeaders: [
        { title: 'Курица', key: 'chicken_id' },
        { title: 'Порода', key: 'breed.name' },
        { title: 'Возраст, лет', key: 'age_years', align: 'end' },
        { title: 'Вес на конец месяца', key: 'weight_grams', align: 'end' },
        { title: 'Яиц за месяц', key: 'eggs_count', align: 'end' },
      ],
      workerHeaders: [
        { title: 'Работник', key: 'full_name' },
        { title: 'Яиц на работника', key: 'allocated_eggs', align: 'end' },
        { title: 'Дней закрепления', key: 'assigned_days', align: 'end' },
        { title: 'Яиц в день', key: 'average_eggs_per_day', align: 'end' },
      ],
      compareHeaders: [
        { title: 'Порода', key: 'breed_name' },
        { title: 'Кур', key: 'chicken_count', align: 'end' },
        { title: 'Яиц/курица факт', key: 'actual_eggs_per_chicken', align: 'end' },
        { title: 'Яиц норма породы', key: 'breed_average_eggs_per_month', align: 'end' },
        { title: 'Яиц среднее фабрики', key: 'farm_average_eggs_per_chicken', align: 'end' },
        { title: 'Норма − фабрика', key: 'egg_indicator_difference', align: 'end' },
        { title: 'Вес факт, г', key: 'actual_average_weight_grams', align: 'end' },
        { title: 'Вес норма, г', key: 'breed_average_weight_grams', align: 'end' },
        { title: 'Вес фабрики, г', key: 'farm_average_weight_grams', align: 'end' },
        { title: 'Норма − фабрика, г', key: 'weight_indicator_difference_grams', align: 'end' },
      ],
    }
  },
  computed: {
    breedItems() {
      return this.breeds.map((b) => ({ value: b.id, title: b.name }))
    },
    countBreeds() {
      const map = new Map((this.results.counts || []).map((row) => [row.breed_id, row.breed_name]))
      return [...map].map(([id, name]) => ({ id, name })).sort((a, b) => a.name.localeCompare(b.name))
    },
    countWorkshops() {
      const map = new Map(
        (this.results.counts || []).map((row) => [
          row.workshop_id,
          { id: row.workshop_id, number: row.workshop_number, name: row.workshop_name },
        ]),
      )
      return [...map.values()].sort((a, b) => a.number - b.number)
    },
  },
  watch: {
    tab(value) {
      if (value === 'counts' && !this.results.counts) this.loadCounts()
    },
  },
  async mounted() {
    try {
      this.breeds = await fetchAll('/api/breeds/')
      this.top.breed_id = this.breeds[0]?.id ?? null
    } catch (error) {
      this.error = errorText(error)
    }
    this.loadEggs()
  },
  methods: {
    formatNumber,
    sum(rows, key) {
      return rows.reduce((total, row) => total + Number(row[key] || 0), 0)
    },
    signed(value) {
      if (value === null || value === undefined) return '—'
      const number = Number(value)
      return `${number > 0 ? '+' : ''}${formatNumber(number, 2)}`
    },
    diffClass(value) {
      return Number(value) > 0 ? 'text-success' : Number(value) < 0 ? 'text-error' : ''
    },
    countCell(workshopId, breedId) {
      return (this.results.counts || [])
        .filter((row) => row.workshop_id === workshopId && (breedId === undefined || row.breed_id === breedId))
        .reduce((total, row) => total + row.chicken_count, 0)
    },
    // Общий вызов аналитики: пустые параметры не отправляются.
    async fetch(key, url, params = {}) {
      this.loading = key
      this.error = ''
      try {
        const query = Object.fromEntries(Object.entries(params).filter(([, value]) => value !== '' && value !== null))
        this.results[key] = (await http.get(url, { params: query })).data
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.loading = ''
      }
    },
    loadEggs() {
      return this.fetch('eggs', '/api/analytics/chicken-eggs/', this.eggs)
    },
    loadTop() {
      return this.fetch('top', '/api/analytics/top-workshop/', this.top)
    },
    loadWorkers() {
      return this.fetch('workers', '/api/analytics/worker-egg-average/', this.workers)
    },
    loadCounts() {
      return this.fetch('counts', '/api/analytics/breed-workshop-counts/')
    },
    loadCompare() {
      return this.fetch('compare', '/api/analytics/breed-comparison/', this.compare)
    },
  },
}
</script>
