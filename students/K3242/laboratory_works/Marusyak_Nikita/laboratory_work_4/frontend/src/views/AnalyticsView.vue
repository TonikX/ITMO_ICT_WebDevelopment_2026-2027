<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import api from '../services/api'

const queries = [
  { title: 'Организации с общими страховыми агентами', value: 'related' },
  { title: 'Количество договоров каждого агента за период', value: 'counts' },
  { title: 'Сотрудники коллективных договоров', value: 'colleagues' },
  { title: 'Суммы страховых выплат за период', value: 'payouts' },
]

const mode = ref('related')
const organizations = ref([])
const persons = ref([])
const organizationId = ref(null)
const personId = ref(null)
const today = new Date().toISOString().slice(0, 10)
const date = ref(today)
const dateFrom = ref(`${today.slice(0, 4)}-01-01`)
const dateTo = ref(today)
const result = ref(null)
const loading = ref(false)
const error = ref('')

const isPeriod = computed(() =>
  ['counts', 'payouts'].includes(mode.value)
)

const headers = computed(() => ({
  related: [
    { title: 'Код', key: 'code' },
    { title: 'Организация', key: 'full_name' },
    { title: 'Адрес', key: 'address' },
    { title: 'Специализация', key: 'specialization' },
  ],
  counts: [
    { title: 'Страховой агент', key: 'full_name' },
    { title: 'Индивидуальные', key: 'individual_count' },
    { title: 'Коллективные', key: 'collective_count' },
    { title: 'Всего', key: 'total_count' },
  ],
  colleagues: [
    { title: 'Договор', key: 'number' },
    { title: 'Организация', key: 'organization' },
    { title: 'Сотрудник', key: 'person' },
    { title: 'Категория риска', key: 'category' },
    { title: 'Страховая сумма', key: 'insured_sum' },
  ],
  payouts: [
    { title: 'Тип договора', key: 'type' },
    { title: 'Сумма выплат', key: 'amount' },
  ],
}[mode.value]))

const rows = computed(() => {
  if (result.value === null) return []

  if (mode.value === 'colleagues') {
    return result.value.flatMap(c => c.employees.map(member => ({
      number: c.number,
      organization: c.organization.short_name,
      person: member.person.full_name,
      category: member.rate.category.name,
      insured_sum: member.rate.insured_sum,
    })))
  }

  if (mode.value === 'payouts') {
    return [
      { type: 'Индивидуальный', amount: result.value.individual },
      { type: 'Коллективный', amount: result.value.collective },
    ]
  }

  return result.value
})

watch(mode, () => {
  result.value = null
  error.value = ''
})

onMounted(async () => {
  try {
    const [orgs, people] = await Promise.all([
      api.get('/api/organizations/'),
      api.get('/api/persons/'),
    ])

    organizations.value = orgs.data.results ?? orgs.data
    persons.value = people.data.results ?? people.data
  } catch {
    error.value = 'Не удалось загрузить справочники'
  }
})

async function run() {
  error.value = ''
  result.value = null

  if (isPeriod.value && dateFrom.value > dateTo.value) {
    error.value = 'Дата начала не может быть позже даты окончания'
    return
  }

  loading.value = true

  const period = {
    date_from: dateFrom.value,
    date_to: dateTo.value,
  }

  try {
    let response

    switch (mode.value) {
      case 'related':
        response = await api.get(
          `/api/analytics/organizations/${organizationId.value}/related/`,
          { params: { date: date.value } }
        )
        break

      case 'counts':
        response = await api.get(
          '/api/analytics/agents/contracts/',
          { params: period }
        )
        break

      case 'colleagues':
        response = await api.get(
          `/api/analytics/persons/${personId.value}/colleagues/`,
          { params: { date: date.value } }
        )
        break

      case 'payouts':
        response = await api.get(
          '/api/analytics/case-payouts/',
          { params: period }
        )
        break
    }

    result.value = response.data
  } catch (e) {
    error.value = e.response?.data
      ? Object.values(e.response.data).flat().join(' ')
      : 'Ошибка соединения с сервером'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <v-container class="py-8">
    <h1 class="mb-6">Аналитика</h1>

    <v-card class="pa-6 mb-6">
      <v-select
        v-model="mode"
        :items="queries"
        label="Аналитический запрос"
        variant="outlined"
        :disabled="loading"
      />

      <v-select
        v-if="mode === 'related'"
        v-model="organizationId"
        :items="organizations"
        item-title="short_name"
        item-value="id"
        label="Организация"
        variant="outlined"
      />

      <v-select
        v-if="mode === 'colleagues'"
        v-model="personId"
        :items="persons"
        item-title="full_name"
        item-value="id"
        label="Физическое лицо"
        variant="outlined"
      />

      <v-row v-if="isPeriod">
        <v-col cols="12" md="6">
          <v-text-field
            v-model="dateFrom"
            label="Начало периода"
            type="date"
            variant="outlined"
          />
        </v-col>

        <v-col cols="12" md="6">
          <v-text-field
            v-model="dateTo"
            label="Окончание периода"
            type="date"
            variant="outlined"
          />
        </v-col>
      </v-row>

      <v-text-field
        v-else
        v-model="date"
        label="Дата анализа"
        type="date"
        variant="outlined"
      />

      <v-btn
        color="indigo-darken-4"
        prepend-icon="mdi-chart-box-outline"
        :loading="loading"
        :disabled="(mode === 'related' && !organizationId) ||
          (mode === 'colleagues' && !personId) ||
          (isPeriod ? !dateFrom || !dateTo : !date)"
        @click="run"
      >
        Выполнить запрос
      </v-btn>
    </v-card>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card v-if="result !== null">
      <v-card-title>Результаты запроса</v-card-title>
      <v-data-table
        :headers="headers"
        :items="rows"
        no-data-text="По заданным параметрам ничего не найдено"
      />
    </v-card>
  </v-container>
</template>
