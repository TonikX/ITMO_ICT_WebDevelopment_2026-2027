<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { dateText, errorText, fullName, http, list, money } from '../api'
import ContractForm from '../components/ContractForm.vue'
import EditDialog from '../components/EditDialog.vue'

const route = useRoute()
const contract = ref(null)
const nested = ref(null)
const agents = ref([])
const organizations = ref([])
const individuals = ref([])
const risks = ref([])
const tariffs = ref([])
const insured = ref([])
const loading = ref(true)
const error = ref('')
const contractDialog = ref(false)
const tariffDialog = ref(false)
const insuredDialog = ref(false)
const tariffRecord = ref({})
const insuredRecord = ref({})
const riskItems = computed(() => risks.value.map((item) => ({ title: item.name, value: item.id })))
const tariffFields = computed(() => [
  { key: 'risk_category', label: 'Категория риска', items: riskItems.value, required: true },
  { key: 'payout_amount', label: 'Сумма по тарифу, руб.', type: 'number', required: true },
])
const insuredFields = computed(() => [
  { key: 'individual', label: 'Застрахованный', required: true,
    items: individuals.value.map((item) => ({ title: fullName(item), value: item.id })) },
  { key: 'risk_category', label: 'Категория риска', items: riskItems.value, required: true },
])
const tariffRows = computed(() => tariffs.value.map((item) => ({
  ...item, risk: risks.value.find((risk) => risk.id === item.risk_category)?.name,
})))
const insuredRows = computed(() => insured.value.map((item) => ({
  ...item, person: fullName(individuals.value.find((person) => person.id === item.individual)),
  risk: risks.value.find((risk) => risk.id === item.risk_category)?.name,
})))

async function load() {
  loading.value = true
  error.value = ''
  try {
    const [detail, expanded, agentList, orgList, personList, riskList, tariffList, insuredList] = await Promise.all([
      http.get(`/api/contracts/${route.params.id}/`), http.get(`/api/contracts/${route.params.id}/nested/`),
      list('agents'), list('organizations'), list('individuals'), list('risk-categories'), list('tariffs'), list('insured-persons'),
    ])
    contract.value = detail.data
    nested.value = expanded.data
    agents.value = agentList
    organizations.value = orgList
    individuals.value = personList
    risks.value = riskList
    tariffs.value = tariffList.filter((item) => item.contract === detail.data.id)
    insured.value = insuredList.filter((item) => item.contract === detail.data.id)
  } catch (err) {
    error.value = errorText(err)
  } finally {
    loading.value = false
  }
}

function editTariff(item = {}) {
  tariffRecord.value = item
  tariffDialog.value = true
}

function editInsured(item = {}) {
  insuredRecord.value = item
  insuredDialog.value = true
}

onMounted(load)
</script>

<template>
  <v-btn to="/contracts" variant="text" prepend-icon="mdi-arrow-left" class="mb-4">
    К договорам
  </v-btn>
  <v-alert v-if="error" type="error" class="mb-4">
    {{ error }}
    <v-btn variant="text" @click="load">
      Повторить
    </v-btn>
  </v-alert>
  <v-progress-linear v-if="loading" indeterminate color="primary" />
  <template v-if="contract && nested">
    <div class="page-heading">
      <h1>
        Договор № {{ contract.id }}
      </h1>
      <v-btn color="primary" @click="contractDialog = true">
        Изменить договор
      </v-btn>
    </div>
    <v-card class="pa-6 mb-6">
      <v-row>
        <v-col cols="12" md="4">
          <div class="data-label">
            Тип договора
          </div>
          <div>
            {{ nested.contract_type_display }}
          </div>
        </v-col>
        <v-col cols="12" md="4">
          <div class="data-label">
            Страхователь
          </div>
          <div>
            {{ nested.organization || nested.individual }}
          </div>
        </v-col>
        <v-col cols="12" md="4">
          <div class="data-label">
            Агент
          </div>
          <div>
            {{ nested.agent }}
          </div>
        </v-col>
        <v-col cols="12" md="4">
          <div class="data-label">
            Дата заключения
          </div>
          {{ dateText(contract.conclusion_date) }}
        </v-col>
        <v-col cols="12" md="4">
          <div class="data-label">
            Начало действия
          </div>
          {{ dateText(contract.start_date) }}
        </v-col>
        <v-col cols="12" md="4">
          <div class="data-label">
            Окончание действия
          </div>
          {{ dateText(contract.end_date) }}
        </v-col>
      </v-row>
    </v-card>
    <div class="page-heading">
      <h2 class="section-title mb-0">
        Тарифы по категориям риска
      </h2>
      <v-btn variant="outlined" @click="editTariff()">
        Добавить тариф
      </v-btn>
    </div>
    <v-card class="mb-6">
      <v-data-table
        :headers="[{ title: 'Категория', key: 'risk' }, { title: 'Сумма по тарифу', key: 'payout_amount' }, { title: 'Действия', key: 'actions', sortable: false }]"
        :items="tariffRows"
      >
        <template #item.payout_amount="{ item }">
          {{ money(item.payout_amount) }}
        </template>
        <template #item.actions="{ item }">
          <v-btn size="small" variant="text" @click="editTariff(item)">
            Изменить тариф
          </v-btn>
        </template>
      </v-data-table>
    </v-card>
    <div class="page-heading">
      <h2 class="section-title mb-0">
        Застрахованные
      </h2>
      <v-btn variant="outlined" @click="editInsured()">
        Добавить застрахованного
      </v-btn>
    </div>
    <v-card>
      <v-data-table
        :headers="[{ title: 'ФИО', key: 'person' }, { title: 'Категория риска', key: 'risk' }, { title: 'Действия', key: 'actions', sortable: false }]"
        :items="insuredRows"
      >
        <template #item.actions="{ item }">
          <v-btn size="small" variant="text" @click="editInsured(item)">
            Изменить категорию
          </v-btn>
        </template>
      </v-data-table>
    </v-card>
    <ContractForm
      v-model="contractDialog"
      :record="contract"
      :agents="agents"
      :organizations="organizations"
      :individuals="individuals"
      @saved="load"
    />
    <EditDialog
      v-model="tariffDialog"
      resource="tariffs"
      :title="tariffRecord.id ? 'Изменить тариф' : 'Новый тариф'"
      :fields="tariffFields"
      :record="tariffRecord"
      :fixed="{ contract: contract.id }"
      @saved="load"
    />
    <EditDialog
      v-model="insuredDialog"
      resource="insured-persons"
      title="Застрахованный по договору"
      :fields="insuredFields"
      :record="insuredRecord"
      :fixed="{ contract: contract.id }"
      @saved="load"
    />
  </template>
</template>
