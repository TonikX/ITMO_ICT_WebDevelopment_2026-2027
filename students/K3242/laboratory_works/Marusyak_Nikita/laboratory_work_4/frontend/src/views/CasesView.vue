<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../services/api'

const items = ref([])
const contracts = ref([])
const persons = ref([])
const form = ref({})
const dialog = ref(false)
const editingId = ref(null)
const error = ref('')
const loading = ref(false)
const search = ref('')

const decisions = [
  { title: 'На рассмотрении', value: 'pending' },
  { title: 'Одобрено', value: 'approved' },
  { title: 'Отказано', value: 'rejected' },
]

const headers = [
  { title: 'Договор', key: 'contract_number' },
  { title: 'Застрахованное лицо', key: 'person_name' },
  { title: 'Дата случая', key: 'event_date' },
  { title: 'Причина', key: 'reason' },
  { title: 'Решение', key: 'decision_label' },
  { title: 'Выплата', key: 'payout' },
  { title: 'Действия', key: 'actions', sortable: false },
]

const rows = computed(() => items.value.map(item => ({
  ...item,
  contract_number: contracts.value.find(c => c.id === item.contract)?.number ?? '—',
  person_name: persons.value.find(p => p.id === item.person)?.full_name ?? '—',
  decision_label: decisions.find(d => d.value === item.decision)?.title,
})))

const selectedContract = computed(() =>
  contracts.value.find(c => c.id === form.value.contract)
)

const availablePersons = computed(() => {
  const contract = selectedContract.value
  if (!contract) return []

  if (contract.contract_type === 'individual') {
    return persons.value.filter(p => p.id === contract.person)
  }

  return persons.value.filter(p =>
    (contract.employees ?? []).includes(p.id)
  )
})

function showError(e) {
  error.value = e.response?.data
    ? Object.values(e.response.data).flat().join(' ')
    : 'Ошибка соединения с сервером'
}

async function load() {
  loading.value = true

  try {
    const [cases, contractList, personList] = await Promise.all([
      api.get('/api/cases/'),
      api.get('/api/contracts/'),
      api.get('/api/persons/'),
    ])

    items.value = cases.data.results ?? cases.data
    contracts.value = contractList.data.results ?? contractList.data
    persons.value = personList.data.results ?? personList.data
  } catch (e) {
    showError(e)
  } finally {
    loading.value = false
  }
}

function open(item = null) {
  error.value = ''
  editingId.value = item?.id ?? null

  form.value = item ? {
    contract: item.contract,
    person: item.person,
    event_date: item.event_date,
    reason: item.reason,
    decision: item.decision,
    payout: item.payout,
  } : {
    contract: null,
    person: null,
    event_date: new Date().toISOString().slice(0, 10),
    reason: '',
    decision: 'pending',
    payout: '0.00',
  }

  dialog.value = true
}

function changeContract() {
  form.value.person = null

  if (availablePersons.value.length === 1) {
    form.value.person = availablePersons.value[0].id
  }
}

async function save() {
  error.value = ''
  loading.value = true

  const data = {
    ...form.value,
    payout: form.value.decision === 'approved'
      ? form.value.payout
      : '0.00',
  }

  try {
    if (editingId.value !== null) {
      await api.patch(`/api/cases/${editingId.value}/`, data)
    } else {
      await api.post('/api/cases/', data)
    }

    dialog.value = false
    await load()
  } catch (e) {
    showError(e)
  } finally {
    loading.value = false
  }
}

async function remove(item) {
  if (!confirm('Удалить страховой случай?')) return

  try {
    await api.delete(`/api/cases/${item.id}/`)
    await load()
  } catch (e) {
    showError(e)
  }
}

onMounted(load)
</script>

<template>
  <v-container class="py-8">
    <div class="d-flex flex-wrap justify-space-between align-center mb-6">
      <h1>Страховые случаи</h1>

      <v-btn
        color="indigo-darken-4"
        prepend-icon="mdi-plus"
        @click="open()"
      >
        Зарегистрировать случай
      </v-btn>
    </div>

    <v-alert v-if="error && !dialog" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card>
      <v-card-text>
        <v-text-field
          v-model="search"
          label="Поиск страхового случая"
          prepend-inner-icon="mdi-magnify"
          variant="outlined"
          hide-details
          clearable
        />
      </v-card-text>

      <v-data-table
        :headers="headers"
        :items="rows"
        :search="search"
        :loading="loading"
        no-data-text="Нет страховых случаев"
      >
        <template #item.decision_label="{ item }">
          <v-chip
            :color="{
              approved: 'success',
              rejected: 'error',
              pending: 'warning',
            }[item.decision]"
            size="small"
          >
            {{ item.decision_label }}
          </v-chip>
        </template>

        <template #item.actions="{ item }">
          <v-btn
            icon="mdi-pencil"
            color="primary"
            variant="text"
            @click="open(item)"
          />

          <v-btn
            icon="mdi-delete"
            color="error"
            variant="text"
            @click="remove(item)"
          />
        </template>
      </v-data-table>
    </v-card>

    <v-dialog v-model="dialog" max-width="600">
      <v-card class="pa-4">
        <v-card-title>
          {{ editingId !== null
            ? 'Редактирование страхового случая'
            : 'Регистрация страхового случая' }}
        </v-card-title>

        <v-card-text>
          <v-alert v-if="error" type="error" class="mb-4">
            {{ error }}
          </v-alert>

          <v-form @submit.prevent="save">
            <v-select
              v-model="form.contract"
              :items="contracts"
              item-title="number"
              item-value="id"
              label="Страховой договор"
              variant="outlined"
              @update:model-value="changeContract"
            />

            <v-select
              v-model="form.person"
              :items="availablePersons"
              item-title="full_name"
              item-value="id"
              label="Застрахованное лицо"
              :disabled="!form.contract"
              variant="outlined"
            />

            <v-text-field
              v-model="form.event_date"
              label="Дата страхового случая"
              type="date"
              variant="outlined"
            />

            <v-textarea
              v-model="form.reason"
              label="Причина страхового случая"
              variant="outlined"
              rows="3"
            />

            <v-select
              v-model="form.decision"
              :items="decisions"
              label="Решение"
              variant="outlined"
            />

            <v-text-field
              v-if="form.decision === 'approved'"
              v-model="form.payout"
              type="number"
              min="0.01"
              step="0.01"
              label="Сумма выплаты"
              variant="outlined"
            />

            <v-btn variant="text" @click="dialog = false">
              Отмена
            </v-btn>

            <v-btn
              type="submit"
              color="indigo-darken-4"
              :loading="loading"
              :disabled="!form.contract || !form.person ||
                !form.event_date || !form.reason ||
                (form.decision === 'approved' && !(Number(form.payout) > 0))"
            >
              Сохранить
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-dialog>
  </v-container>
</template>
