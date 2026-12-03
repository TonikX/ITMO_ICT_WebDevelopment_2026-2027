<script setup>
import { computed, onMounted, ref } from 'vue'
import { dateText, errorText, fullName, list } from '../api'
import { contractTypes } from '../fields'
import ContractForm from '../components/ContractForm.vue'

const contracts = ref([])
const agents = ref([])
const organizations = ref([])
const individuals = ref([])
const loading = ref(true)
const error = ref('')
const dialog = ref(false)
const record = ref({})
const search = ref('')
const type = ref(null)
const headers = [
  { title: 'Номер', key: 'id' },
  { title: 'Тип', key: 'contract_type_display' },
  { title: 'Страхователь', key: 'client' },
  { title: 'Агент', key: 'agent_name' },
  { title: 'Начало', key: 'start_date' },
  { title: 'Окончание', key: 'end_date' },
  { title: 'Действия', key: 'actions', sortable: false },
]
const rows = computed(() => contracts.value.filter((item) => !type.value || item.contract_type === type.value).map((item) => ({
  ...item,
  client: clientName(item),
  agent_name: fullName(agents.value.find((agent) => agent.id === item.agent)),
})))

function clientName(contract) {
  const organization = organizations.value.find((item) => item.id === contract.organization)
  if (organization) return organization.short_name || organization.full_name
  return fullName(individuals.value.find((person) => person.id === contract.individual))
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    [contracts.value, agents.value, organizations.value, individuals.value] = await Promise.all([
      list('contracts'), list('agents'), list('organizations'), list('individuals'),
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

onMounted(load)
</script>

<template>
  <div class="page-heading">
    <h1>
      Страховые договоры
    </h1>
    <v-btn color="primary" prepend-icon="mdi-plus" :disabled="loading || !!error" @click="edit()">
      Новый договор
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
          label="Поиск по договорам"
          hide-details
          prepend-inner-icon="mdi-magnify"
        />
      </v-col>
      <v-col cols="12" md="4">
        <v-select
          v-model="type"
          label="Тип договора"
          :items="contractTypes"
          clearable
          hide-details
        />
      </v-col>
    </v-row>
    <v-data-table :headers="headers" :items="rows" :search="search" :loading="loading">
      <template #item.id="{ item }">
        <router-link :to="`/contracts/${item.id}`">
          № {{ item.id }}
        </router-link>
      </template>
      <template #item.start_date="{ item }">
        {{ dateText(item.start_date) }}
      </template>
      <template #item.end_date="{ item }">
        {{ dateText(item.end_date) }}
      </template>
      <template #item.actions="{ item }">
        <v-btn size="small" variant="text" :to="`/contracts/${item.id}`">
          Открыть
        </v-btn>
        <v-btn size="small" variant="text" @click="edit(item)">
          Изменить
        </v-btn>
      </template>
    </v-data-table>
  </v-card>
  <ContractForm
    v-model="dialog"
    :record="record"
    :agents="agents"
    :organizations="organizations"
    :individuals="individuals"
    @saved="load"
  />
</template>
