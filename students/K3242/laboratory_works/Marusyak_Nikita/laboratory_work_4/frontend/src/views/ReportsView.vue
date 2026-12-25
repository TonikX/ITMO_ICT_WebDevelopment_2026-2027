<script setup>
import { ref, computed, watch } from 'vue'
import api from '../services/api'

const mode = ref('company')
const date = ref(new Date().toISOString().slice(0, 10))
const result = ref(null)
const agents = ref([])
const error = ref('')
const loading = ref(false)

const reportTypes = [
  { title: 'Итоговый отчёт по компании', value: 'company' },
  { title: 'Договоры юридических лиц', value: 'organizations' },
]

const companyHeaders = [
  { title: 'Агент', key: 'full_name' },
  { title: 'Инд. договоры', key: 'individual.count' },
  { title: 'Инд. сумма', key: 'individual.insured_sum' },
  { title: 'Колл. договоры', key: 'collective.count' },
  { title: 'Колл. сумма', key: 'collective.insured_sum' },
  { title: 'Всего договоров', key: 'total_count' },
  { title: 'Общая сумма', key: 'total_insured_sum' },
]

const categoryHeaders = [
  { title: 'Категория риска', key: 'category.name' },
  { title: 'Сумма на сотрудника', key: 'insured_sum' },
  { title: 'Количество сотрудников', key: 'employee_count' },
  { title: 'Общая страховая сумма', key: 'total_insured_sum' },
]

const companyRows = computed(() => {
  if (!result.value || mode.value !== 'company') return []

  return [
    ...result.value.agents,
    {
      full_name: 'Итого по работающим агентам',
      ...result.value.working_agents_total,
    },
    {
      full_name: 'Итого по компании',
      ...result.value.company_total,
    },
  ]
})

watch(mode, () => {
  result.value = null
  error.value = ''
})

function agentName(id) {
  return agents.value.find(a => a.id === id)?.full_name ?? `Агент № ${id}`
}

async function run() {
  error.value = ''
  result.value = null
  loading.value = true

  try {
    if (mode.value === 'company') {
      const response = await api.get('/api/reports/company/', {
        params: { date: date.value },
      })
      result.value = response.data
    } else {
      const [report, agentList] = await Promise.all([
        api.get('/api/analytics/organization-contracts/'),
        api.get('/api/agents/'),
      ])

      result.value = report.data
      agents.value = agentList.data.results ?? agentList.data
    }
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
    <h1 class="mb-6">Отчётность</h1>

    <v-card class="pa-6 mb-6">
      <v-select
        v-model="mode"
        :items="reportTypes"
        label="Вид отчёта"
        variant="outlined"
        :disabled="loading"
      />

      <v-text-field
        v-if="mode === 'company'"
        v-model="date"
        type="date"
        label="Дата отчёта"
        variant="outlined"
      />

      <v-btn
        color="indigo-darken-4"
        prepend-icon="mdi-file-chart-outline"
        :loading="loading"
        :disabled="mode === 'company' && !date"
        @click="run"
      >
        Сформировать отчёт
      </v-btn>
    </v-card>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <template v-if="result && mode === 'company'">
      <h2 class="mb-4">Итоги на {{ result.date }}</h2>

      <v-row class="mb-6">
        <v-col cols="12" md="4">
          <v-card class="pa-5">
            <div>Действующих договоров</div>
            <div class="text-h4">
              {{ result.company_total.total_count }}
            </div>
          </v-card>
        </v-col>

        <v-col cols="12" md="4">
          <v-card class="pa-5">
            <div>Работающих агентов</div>
            <div class="text-h4">{{ result.agents.length }}</div>
          </v-card>
        </v-col>

        <v-col cols="12" md="4">
          <v-card class="pa-5">
            <div>Общая страховая сумма</div>
            <div class="text-h4">
              {{ result.company_total.total_insured_sum }}
            </div>
          </v-card>
        </v-col>
      </v-row>

      <v-card>
        <v-data-table
          :headers="companyHeaders"
          :items="companyRows"
          :items-per-page="-1"
          hide-default-footer
        />
      </v-card>
    </template>

    <template v-if="result && mode === 'organizations'">
      <v-alert v-if="!result.length" type="info">
        Нет организаций
      </v-alert>

      <v-expansion-panels multiple>
        <v-expansion-panel
          v-for="org in result"
          :key="org.organization.id"
        >
          <v-expansion-panel-title>
            {{ org.organization.full_name }}
            — договоров: {{ org.contracts.length }}
          </v-expansion-panel-title>

          <v-expansion-panel-text>
            <v-row class="mb-4">
              <v-col cols="12" md="4">
                Сумма тарифов: <strong>{{ org.category_sum }}</strong>
              </v-col>
              <v-col cols="12" md="4">
                Страховое покрытие: <strong>{{ org.total_insured_sum }}</strong>
              </v-col>
              <v-col cols="12" md="4">
                Выплачено: <strong>{{ org.total_payout }}</strong>
              </v-col>
            </v-row>

            <v-alert v-if="!org.contracts.length" type="info" variant="tonal">
              У организации нет коллективных договоров
            </v-alert>

            <v-card
              v-for="contract in org.contracts"
              :key="contract.contract_id"
              variant="outlined"
              class="mb-4"
            >
              <v-card-title>Договор № {{ contract.number }}</v-card-title>

              <v-card-text>
                <p>Агент: {{ agentName(contract.agent_id) }}</p>
                <p>Дата заключения: {{ contract.signed_at }}</p>
                <p>Период: {{ contract.start_date }} — {{ contract.end_date }}</p>
                <p>Сумма тарифов: {{ contract.category_sum }}</p>
                <p>Общая страховая сумма: {{ contract.total_insured_sum }}</p>
                <p>Фактические выплаты: {{ contract.total_payout }}</p>
              </v-card-text>

              <v-data-table
                :headers="categoryHeaders"
                :items="contract.categories"
                :items-per-page="-1"
                hide-default-footer
                no-data-text="Нет категорий риска"
              />
            </v-card>
          </v-expansion-panel-text>
        </v-expansion-panel>
      </v-expansion-panels>
    </template>
  </v-container>
</template>
