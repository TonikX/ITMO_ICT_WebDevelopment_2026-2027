<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { dateText, errorText, fullName, http, list } from '../api'
import { agentFields } from '../fields'
import EditDialog from '../components/EditDialog.vue'

const route = useRoute()
const agent = ref(null)
const employment = ref([])
const error = ref('')
const loading = ref(true)
const agentDialog = ref(false)
const employmentDialog = ref(false)
const record = ref({})
const employmentFields = [
  { key: 'hire_date', label: 'Дата приема', type: 'date', required: true },
  { key: 'fire_date', label: 'Дата увольнения', type: 'date', nullable: true },
]

async function load() {
  loading.value = true
  error.value = ''
  try {
    const [detail, contracts] = await Promise.all([
      http.get(`/api/agents/${route.params.id}/`), list('employment-contracts'),
    ])
    agent.value = detail.data
    employment.value = contracts.filter((item) => item.agent === detail.data.id)
  } catch (err) {
    error.value = errorText(err)
  } finally {
    loading.value = false
  }
}

function editEmployment(item = {}) {
  record.value = item
  employmentDialog.value = true
}

function validate(values) {
  if (values.fire_date && values.fire_date < values.hire_date) return 'Дата увольнения должна быть не раньше даты приема'
  return ''
}

onMounted(load)
</script>

<template>
  <v-btn to="/agents" variant="text" prepend-icon="mdi-arrow-left" class="mb-4">
    К агентам
  </v-btn>
  <v-alert v-if="error" type="error" class="mb-4">
    {{ error }}
    <v-btn variant="text" @click="load">
      Повторить
    </v-btn>
  </v-alert>
  <v-progress-linear v-if="loading" indeterminate color="primary" />
  <template v-if="agent">
    <div class="page-heading">
      <h1>
        {{ fullName(agent) }}
      </h1>
      <v-btn color="primary" @click="agentDialog = true">
        Изменить данные
      </v-btn>
    </div>
    <v-card class="pa-6 mb-6">
      <v-row>
        <v-col v-for="field in agentFields" :key="field.key" cols="12" md="4">
          <div class="data-label">
            {{ field.label }}
          </div>
          <div>
            {{ agent[field.key] || '-' }}
          </div>
        </v-col>
      </v-row>
    </v-card>
    <div class="page-heading">
      <h2 class="section-title mb-0">
        Трудовые договоры
      </h2>
      <v-btn variant="outlined" @click="editEmployment()">
        Оформить прием
      </v-btn>
    </div>
    <v-card>
      <v-data-table
        :items="employment"
        :headers="[{ title: 'Дата приема', key: 'hire_date' }, { title: 'Дата увольнения', key: 'fire_date' }, { title: 'Действия', key: 'actions', sortable: false }]"
      >
        <template #item.hire_date="{ item }">
          {{ dateText(item.hire_date) }}
        </template>
        <template #item.fire_date="{ item }">
          {{ item.fire_date ? dateText(item.fire_date) : 'Работает' }}
        </template>
        <template #item.actions="{ item }">
          <v-btn variant="text" size="small" @click="editEmployment(item)">
            {{ item.fire_date ? 'Изменить даты' : 'Оформить увольнение' }}
          </v-btn>
        </template>
      </v-data-table>
    </v-card>
    <EditDialog
      v-model="agentDialog"
      resource="agents"
      title="Данные агента"
      :fields="agentFields"
      :record="agent"
      @saved="load"
    />
    <EditDialog
      v-model="employmentDialog"
      resource="employment-contracts"
      title="Трудовой договор"
      :fields="employmentFields"
      :record="record"
      :fixed="{ agent: agent.id }"
      :validate="validate"
      @saved="load"
    />
  </template>
</template>
