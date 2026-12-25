<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../services/api'

const props = defineProps({
  kind: String,
})

const individual = computed(() => props.kind === 'individual')
const items = ref([])
const agents = ref([])
const holders = ref([])
const form = ref({})
const dialog = ref(false)
const editingId = ref(null)
const error = ref('')
const loading = ref(false)
const search = ref('')

const today = new Date().toISOString().slice(0, 10)

const title = computed(() => individual.value
  ? 'Индивидуальные договоры'
  : 'Коллективные договоры')

const headers = computed(() => [
  { title: 'Номер', key: 'number' },
  {
    title: individual.value ? 'Страхователь' : 'Организация',
    key: 'holder_name',
  },
  { title: 'Агент', key: 'agent_name' },
  { title: 'Начало действия', key: 'start_date' },
  { title: 'Окончание', key: 'end_date' },
  ...(individual.value
    ? [{ title: 'Страховая сумма', key: 'individual_sum' }]
    : []),
  { title: 'Действия', key: 'actions', sortable: false },
])

const rows = computed(() => items.value
  .filter(item => item.contract_type === props.kind)
  .map(item => {
    const holder = holders.value.find(h =>
      h.id === (individual.value ? item.person : item.organization)
    )

    return {
      ...item,
      holder_name: holder?.full_name ?? holder?.short_name ?? '—',
      agent_name: agents.value.find(a => a.id === item.agent)?.full_name ?? '—',
    }
  })
)

function showError(e) {
  error.value = e.response?.data
    ? Object.values(e.response.data).flat().join(' ')
    : 'Ошибка соединения с сервером'
}

async function load() {
  loading.value = true

  try {
    const [contracts, agentList, holderList] = await Promise.all([
      api.get('/api/contracts/'),
      api.get('/api/agents/'),
      api.get(individual.value ? '/api/persons/' : '/api/organizations/'),
    ])

    items.value = contracts.data.results ?? contracts.data
    agents.value = agentList.data.results ?? agentList.data
    holders.value = holderList.data.results ?? holderList.data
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
    number: item.number,
    agent: item.agent,
    holder: individual.value ? item.person : item.organization,
    signed_at: item.signed_at,
    start_date: item.start_date,
    end_date: item.end_date,
    individual_sum: item.individual_sum,
  } : {
    number: '',
    agent: null,
    holder: null,
    signed_at: today,
    start_date: today,
    end_date: '',
    individual_sum: '',
  }

  dialog.value = true
}

async function save() {
  error.value = ''
  loading.value = true

  const data = {
    number: form.value.number,
    contract_type: props.kind,
    agent: form.value.agent,
    person: individual.value ? form.value.holder : null,
    organization: individual.value ? null : form.value.holder,
    signed_at: form.value.signed_at,
    start_date: form.value.start_date,
    end_date: form.value.end_date,
    individual_sum: individual.value ? form.value.individual_sum : null,
  }

  try {
    if (editingId.value !== null) {
      await api.patch(`/api/contracts/${editingId.value}/`, data)
    } else {
      await api.post('/api/contracts/', data)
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
  if (!confirm('Удалить договор и связанные с ним данные?')) return

  try {
    await api.delete(`/api/contracts/${item.id}/`)
    await load()
  } catch (e) {
    showError(e)
  }
}

onMounted(load)
</script>

<template>
  <v-container class="py-8">
    <div class="d-flex flex-wrap align-center justify-space-between mb-6">
      <h1>{{ title }}</h1>

      <v-btn
        color="indigo-darken-4"
        prepend-icon="mdi-plus"
        @click="open()"
      >
        Оформить договор
      </v-btn>
    </div>

    <v-alert v-if="error && !dialog" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card>
      <v-card-text>
        <v-text-field
          v-model="search"
          label="Поиск договора"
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
        no-data-text="Нет договоров"
      >
        <template #item.actions="{ item }">
          <v-btn
            v-if="!individual"
            icon="mdi-account-group"
            variant="text"
            color="indigo-darken-4"
            :to="`/collective-contracts/${item.id}`"
            title="Тарифы и сотрудники"
          />
          <v-btn
            icon="mdi-pencil"
            variant="text"
            color="primary"
            @click="open(item)"
          />
          <v-btn
            icon="mdi-delete"
            variant="text"
            color="error"
            @click="remove(item)"
          />
        </template>
      </v-data-table>
    </v-card>

    <v-dialog v-model="dialog" max-width="600">
      <v-card class="pa-4">
        <v-card-title>
          {{ editingId !== null ? 'Редактирование' : 'Оформление договора' }}
        </v-card-title>

        <v-card-text>
          <v-alert v-if="error" type="error" class="mb-4">
            {{ error }}
          </v-alert>

          <v-form @submit.prevent="save">
            <v-text-field
              v-model="form.number"
              label="Номер договора"
              variant="outlined"
            />

            <v-select
              v-model="form.holder"
              :items="holders"
              :item-title="individual ? 'full_name' : 'short_name'"
              item-value="id"
              :label="individual ? 'Физическое лицо' : 'Организация'"
              :disabled="editingId !== null"
              variant="outlined"
            />

            <v-select
              v-model="form.agent"
              :items="agents"
              item-title="full_name"
              item-value="id"
              label="Страховой агент"
              variant="outlined"
            />

            <v-text-field
              v-model="form.signed_at"
              type="date"
              label="Дата заключения"
              variant="outlined"
            />

            <v-text-field
              v-model="form.start_date"
              type="date"
              label="Начало действия"
              variant="outlined"
            />

            <v-text-field
              v-model="form.end_date"
              type="date"
              label="Окончание действия"
              variant="outlined"
            />

            <v-text-field
              v-if="individual"
              v-model="form.individual_sum"
              type="number"
              min="0.01"
              step="0.01"
              label="Страховая сумма"
              variant="outlined"
            />

            <v-btn variant="text" @click="dialog = false">
              Отмена
            </v-btn>

            <v-btn
              type="submit"
              color="indigo-darken-4"
              :loading="loading"
              :disabled="!form.number || !form.holder || !form.agent ||
                !form.signed_at || !form.start_date || !form.end_date ||
                (individual && !(Number(form.individual_sum) > 0))"
            >
              Сохранить
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-dialog>
  </v-container>
</template>
