<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { dateText, errorText, http, money } from '../api'

const tab = ref('agents')
const period = reactive({ date_from: `${new Date().getFullYear()}-01-01`, date_to: `${new Date().getFullYear()}-12-31` })
const rows = ref([])
const firm = ref(null)
const error = ref('')
const loading = ref(false)
const periodReport = computed(() => ['agents', 'payouts'].includes(tab.value))
const paths = {
  agents: 'agents/contracts-count', payouts: 'payouts-by-type',
  organizations: 'organizations/report', firm: 'firm-report',
}
const headers = computed(() => {
  if (tab.value === 'agents') return [
    { title: 'Агент', key: 'agent' },
    { title: 'Коллективные договоры', key: 'collective_count' },
    { title: 'Индивидуальные договоры', key: 'individual_count' },
  ]
  if (tab.value === 'payouts') return [
    { title: 'Тип договора', key: 'contract_type' }, { title: 'Фактические выплаты', key: 'total_payout' },
  ]
  return [
    { title: 'Работающий агент', key: 'agent' },
    { title: 'Коллективные', key: 'active_collective_count' },
    { title: 'Индивидуальные', key: 'active_individual_count' },
    { title: 'Сумма по коллективным', key: 'collective_insured_sum' },
    { title: 'Сумма по индивидуальным', key: 'individual_insured_sum' },
  ]
})

async function load() {
  if (loading.value) return
  error.value = ''
  rows.value = []
  firm.value = null
  if (periodReport.value && (!period.date_from || !period.date_to || period.date_to < period.date_from)) {
    error.value = 'Укажи период. Конечная дата должна быть не раньше начальной.'
    return
  }
  loading.value = true
  try {
    const params = periodReport.value ? { ...period } : {}
    const { data } = await http.get(`/api/analytics/${paths[tab.value]}/`, { params })
    if (tab.value === 'firm') {
      rows.value = data.agents
      firm.value = data.firm
    } else {
      rows.value = data
    }
  } catch (err) {
    error.value = errorText(err)
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="page-heading">
    <h1>
      Отчеты
    </h1>
  </div>
  <v-tabs v-model="tab" color="primary" class="mb-5" :disabled="loading" @update:model-value="load">
    <v-tab value="agents">
      Договоры по агентам
    </v-tab>
    <v-tab value="payouts">
      Фактические выплаты
    </v-tab>
    <v-tab value="organizations">
      Договоры организаций
    </v-tab>
    <v-tab value="firm">
      Сводка по фирме
    </v-tab>
  </v-tabs>
  <v-card class="pa-5 mb-5">
    <v-form class="d-flex ga-4 flex-wrap align-center" :disabled="loading" @submit.prevent="load">
      <template v-if="periodReport">
        <v-text-field
          v-model="period.date_from"
          label="Начальная дата"
          type="date"
          hide-details
          style="max-width: 230px"
        />
        <v-text-field
          v-model="period.date_to"
          label="Конечная дата"
          type="date"
          hide-details
          style="max-width: 230px"
        />
      </template>
      <v-btn color="primary" type="submit" :loading="loading">
        Сформировать отчет
      </v-btn>
    </v-form>
  </v-card>
  <v-alert v-if="error" type="error" class="mb-5">
    {{ error }}
  </v-alert>
  <template v-if="tab === 'organizations'">
    <v-alert v-if="!loading && !error && !rows.length" type="info" variant="tonal">
      Нет данных
    </v-alert>
    <v-card v-for="organization in rows" :key="organization.organization" class="pa-5 mb-5">
      <h2 class="section-title">
        {{ organization.organization }}
      </h2>
      <p v-if="!organization.contracts.length">
        Договоров нет
      </p>
      <div v-for="contract in organization.contracts" :key="contract.contract_id" class="mb-5">
        <div class="d-flex ga-4 flex-wrap mb-3">
          <router-link :to="`/contracts/${contract.contract_id}`">
            Договор № {{ contract.contract_id }}
          </router-link>
          <span>
            {{ contract.contract_type }}
          </span>
          <span>
            Агент: {{ contract.agent }}
          </span>
        </div>
        <p class="mb-3">
          Заключен {{ dateText(contract.conclusion_date) }}. Период действия {{ dateText(contract.start_date) }} - {{ dateText(contract.end_date) }}
        </p>
        <v-data-table
          :headers="[{ title: 'Категория риска', key: 'risk_category' }, { title: 'Сумма по тарифу', key: 'payout_amount' }]"
          :items="contract.tariffs"
          :items-per-page="-1"
          hide-default-footer
        >
          <template #item.payout_amount="{ item }">
            {{ money(item.payout_amount) }}
          </template>
        </v-data-table>
        <p class="mt-3 font-weight-medium">
          Сумма по категориям: {{ money(contract.total_payout) }}
        </p>
      </div>
    </v-card>
  </template>
  <v-card v-else>
    <v-data-table :headers="headers" :items="rows" :loading="loading">
      <template #item.total_payout="{ item }">
        {{ money(item.total_payout) }}
      </template>
      <template #item.collective_insured_sum="{ item }">
        {{ money(item.collective_insured_sum) }}
      </template>
      <template #item.individual_insured_sum="{ item }">
        {{ money(item.individual_insured_sum) }}
      </template>
    </v-data-table>
  </v-card>
  <v-card v-if="firm" class="pa-6 mt-5">
    <h2 class="section-title">
      Итого по фирме
    </h2>
    <v-row>
      <v-col cols="12" md="4">
        <div class="data-label">
          Действующие коллективные договоры
        </div>
        <div class="text-h5">
          {{ firm.active_collective_count }}
        </div>
      </v-col>
      <v-col cols="12" md="4">
        <div class="data-label">
          Действующие индивидуальные договоры
        </div>
        <div class="text-h5">
          {{ firm.active_individual_count }}
        </div>
      </v-col>
      <v-col cols="12" md="4">
        <div class="data-label">
          Сумма по тарифам действующих договоров
        </div>
        <div class="text-h5">
          {{ money(firm.total_insured_sum) }}
        </div>
      </v-col>
    </v-row>
  </v-card>
</template>
