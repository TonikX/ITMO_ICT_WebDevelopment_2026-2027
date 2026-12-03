<script setup>
import { computed, onMounted, ref } from 'vue'
import { dateText, errorText, fullName, list, money } from '../api'
import { decisions } from '../fields'
import EditDialog from '../components/EditDialog.vue'

const cases = ref([])
const insured = ref([])
const individuals = ref([])
const loading = ref(true)
const error = ref('')
const search = ref('')
const decision = ref(null)
const dialog = ref(false)
const record = ref({})
const insuredItems = computed(() => insured.value.map((item) => ({
  value: item.id,
  title: `${fullName(individuals.value.find((person) => person.id === item.individual))}, договор № ${item.contract}`,
})))
const fields = computed(() => [
  { key: 'insured_person', label: 'Застрахованный и договор', items: insuredItems.value, required: true },
  { key: 'case_date', label: 'Дата случая', type: 'date', required: true },
  { key: 'reason', label: 'Причина', type: 'textarea' },
  { key: 'decision', label: 'Решение', items: decisions, required: true, default: 'pending' },
  { key: 'payout_amount', label: 'Фактическая выплата, руб. (при решении "Выплачено")', type: 'number', nullable: true },
])
const rows = computed(() => cases.value.filter((item) => !decision.value || item.decision === decision.value).map((item) => ({
  ...item, insured_name: insuredItems.value.find((person) => person.value === item.insured_person)?.title,
})))
const headers = [
  { title: 'Застрахованный', key: 'insured_name' },
  { title: 'Дата', key: 'case_date' },
  { title: 'Причина', key: 'reason' },
  { title: 'Решение', key: 'decision_display' },
  { title: 'Выплата', key: 'payout_amount' },
  { title: 'Действия', key: 'actions', sortable: false },
]

async function load() {
  loading.value = true
  error.value = ''
  try {
    [cases.value, insured.value, individuals.value] = await Promise.all([
      list('insurance-cases'), list('insured-persons'), list('individuals'),
    ])
  } catch (err) {
    error.value = errorText(err)
  } finally {
    loading.value = false
  }
}

function edit(item = {}) {
  record.value = item
  dialog.value = true
}

function validate(values) {
  if (values.decision === 'paid' && String(values.payout_amount).trim() === '') return 'Укажи сумму фактической выплаты'
  return ''
}

function prepare(values) {
  if (values.decision !== 'paid') values.payout_amount = null
  return values
}

onMounted(load)
</script>

<template>
  <div class="page-heading">
    <h1>
      Страховые случаи
    </h1>
    <v-btn color="primary" prepend-icon="mdi-plus" :disabled="loading || !!error" @click="edit()">
      Зарегистрировать случай
    </v-btn>
  </div>
  <v-alert v-if="error" type="error" class="mb-4">
    {{ error }}
    <v-btn variant="text" @click="load">
      Повторить
    </v-btn>
  </v-alert>
  <v-card>
    <v-row class="pa-4" dense>
      <v-col cols="12" md="6">
        <v-text-field
          v-model="search"
          label="Поиск по случаям"
          hide-details
          prepend-inner-icon="mdi-magnify"
        />
      </v-col>
      <v-col cols="12" md="4">
        <v-select v-model="decision" :items="decisions" label="Решение" clearable hide-details />
      </v-col>
    </v-row>
    <v-data-table :items="rows" :headers="headers" :search="search" :loading="loading">
      <template #item.case_date="{ item }">
        {{ dateText(item.case_date) }}
      </template>
      <template #item.payout_amount="{ item }">
        {{ money(item.payout_amount) }}
      </template>
      <template #item.decision_display="{ item }">
        <v-chip
          :color="{ paid: 'success', pending: 'warning', denied: 'error' }[item.decision]"
          size="small"
        >
          {{ item.decision_display }}
        </v-chip>
      </template>
      <template #item.actions="{ item }">
        <v-btn variant="text" size="small" @click="edit(item)">
          Открыть и изменить
        </v-btn>
      </template>
    </v-data-table>
  </v-card>
  <EditDialog
    v-model="dialog"
    resource="insurance-cases"
    :title="record.id ? 'Страховой случай' : 'Новый страховой случай'"
    :fields="fields"
    :record="record"
    :validate="validate"
    :prepare="prepare"
    @saved="load"
  />
</template>
