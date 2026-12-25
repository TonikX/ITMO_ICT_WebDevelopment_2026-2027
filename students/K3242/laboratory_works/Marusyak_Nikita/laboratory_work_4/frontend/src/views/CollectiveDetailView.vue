<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../services/api'

const route = useRoute()
const contractId = Number(route.params.id)

const contract = ref(null)
const persons = ref([])
const categories = ref([])
const dialog = ref(false)
const kind = ref('rate')
const editingId = ref(null)
const form = ref({})
const error = ref('')
const loading = ref(false)

const rates = computed(() => contract.value?.rates ?? [])
const members = computed(() => contract.value?.members ?? [])

const rateOptions = computed(() => rates.value.map(rate => ({
  id: rate.id,
  title: `${rate.category.name} — ${rate.insured_sum}`,
})))

const total = computed(() => members.value.reduce(
  (sum, member) => sum + Number(member.rate.insured_sum), 0
).toFixed(2))

const rateHeaders = [
  { title: 'Категория риска', key: 'category.name' },
  { title: 'Страховая сумма', key: 'insured_sum' },
  { title: 'Действия', key: 'actions', sortable: false },
]

const memberHeaders = [
  { title: 'ФИО сотрудника', key: 'person.full_name' },
  { title: 'Категория риска', key: 'rate.category.name' },
  { title: 'Страховая сумма', key: 'rate.insured_sum' },
  { title: 'Действия', key: 'actions', sortable: false },
]

function showError(e) {
  error.value = e.response?.data
    ? Object.values(e.response.data).flat().join(' ')
    : 'Ошибка соединения с сервером'
}

async function load() {
  loading.value = true

  try {
    const [details, personList, categoryList] = await Promise.all([
      api.get(`/api/contracts/${contractId}/employees/`),
      api.get('/api/persons/'),
      api.get('/api/risk-categories/'),
    ])

    contract.value = details.data
    persons.value = personList.data.results ?? personList.data
    categories.value = categoryList.data.results ?? categoryList.data
  } catch (e) {
    showError(e)
  } finally {
    loading.value = false
  }
}

function open(type, item = null) {
  error.value = ''
  kind.value = type
  editingId.value = item?.id ?? null

  form.value = type === 'rate'
    ? {
        category: item?.category.id ?? null,
        insured_sum: item?.insured_sum ?? '',
      }
    : {
        person: item?.person.id ?? null,
        rate: item?.rate.id ?? null,
      }

  dialog.value = true
}

async function save() {
  error.value = ''
  loading.value = true

  const endpoint = kind.value === 'rate' ? '/api/rates/' : '/api/members/'
  const data = {
    contract: contractId,
    ...form.value,
  }

  try {
    if (editingId.value !== null) {
      await api.patch(`${endpoint}${editingId.value}/`, data)
    } else {
      await api.post(endpoint, data)
    }

    dialog.value = false
    await load()
  } catch (e) {
    showError(e)
  } finally {
    loading.value = false
  }
}

async function remove(type, item) {
  if (!confirm('Удалить запись?')) return

  const endpoint = type === 'rate' ? 'rates' : 'members'

  try {
    await api.delete(`/api/${endpoint}/${item.id}/`)
    await load()
  } catch (e) {
    showError(e)
  }
}

onMounted(load)
</script>

<template>
  <v-container class="py-8">
    <v-btn
      to="/collective-contracts"
      variant="text"
      prepend-icon="mdi-arrow-left"
      class="mb-4"
    >
      Все коллективные договоры
    </v-btn>

    <v-alert v-if="error && !dialog" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <template v-if="contract">
      <h1 class="mb-6">Договор № {{ contract.number }}</h1>

      <v-row class="mb-4">
        <v-col cols="12" md="6">
          <v-card class="pa-5">
            <div>Застрахованных сотрудников</div>
            <div class="text-h4">{{ members.length }}</div>
          </v-card>
        </v-col>

        <v-col cols="12" md="6">
          <v-card class="pa-5">
            <div>Общая страховая сумма</div>
            <div class="text-h4">{{ total }}</div>
          </v-card>
        </v-col>
      </v-row>

      <v-card class="mb-6">
        <v-card-title class="d-flex justify-space-between align-center">
          Тарифы по категориям риска

          <v-btn
            color="indigo-darken-4"
            prepend-icon="mdi-plus"
            @click="open('rate')"
          >
            Добавить тариф
          </v-btn>
        </v-card-title>

        <v-data-table
          :headers="rateHeaders"
          :items="rates"
          :loading="loading"
          no-data-text="Тарифы пока не добавлены"
        >
          <template #item.actions="{ item }">
            <v-btn
              icon="mdi-pencil"
              variant="text"
              color="primary"
              @click="open('rate', item)"
            />
            <v-btn
              icon="mdi-delete"
              variant="text"
              color="error"
              @click="remove('rate', item)"
            />
          </template>
        </v-data-table>
      </v-card>

      <v-card>
        <v-card-title class="d-flex justify-space-between align-center">
          Застрахованные сотрудники

          <v-btn
            color="indigo-darken-4"
            prepend-icon="mdi-account-plus"
            :disabled="!rates.length"
            @click="open('member')"
          >
            Добавить сотрудника
          </v-btn>
        </v-card-title>

        <v-alert v-if="!rates.length" type="info" variant="tonal">
          Сначала добавьте тариф по категории риска.
        </v-alert>

        <v-data-table
          :headers="memberHeaders"
          :items="members"
          :loading="loading"
          no-data-text="Нет застрахованных сотрудников"
        >
          <template #item.actions="{ item }">
            <v-btn
              icon="mdi-pencil"
              variant="text"
              color="primary"
              @click="open('member', item)"
            />
            <v-btn
              icon="mdi-delete"
              variant="text"
              color="error"
              @click="remove('member', item)"
            />
          </template>
        </v-data-table>
      </v-card>
    </template>

    <v-dialog v-model="dialog" max-width="500">
      <v-card class="pa-4">
        <v-card-title>
          {{ kind === 'rate' ? 'Тариф страхования' : 'Застрахованный сотрудник' }}
        </v-card-title>

        <v-card-text>
          <v-alert v-if="error" type="error" class="mb-4">
            {{ error }}
          </v-alert>

          <v-form @submit.prevent="save">
            <template v-if="kind === 'rate'">
              <v-select
                v-model="form.category"
                :items="categories"
                item-title="name"
                item-value="id"
                label="Категория риска"
                :disabled="editingId !== null"
                variant="outlined"
              />

              <v-text-field
                v-model="form.insured_sum"
                label="Страховая сумма на сотрудника"
                type="number"
                min="0.01"
                step="0.01"
                variant="outlined"
              />
            </template>

            <template v-else>
              <v-select
                v-model="form.person"
                :items="persons"
                item-title="full_name"
                item-value="id"
                label="Сотрудник"
                :disabled="editingId !== null"
                variant="outlined"
              />

              <v-select
                v-model="form.rate"
                :items="rateOptions"
                item-title="title"
                item-value="id"
                label="Тариф"
                variant="outlined"
              />
            </template>

            <v-btn variant="text" @click="dialog = false">
              Отмена
            </v-btn>

            <v-btn
              type="submit"
              color="indigo-darken-4"
              :loading="loading"
              :disabled="kind === 'rate'
                ? !form.category || !(Number(form.insured_sum) > 0)
                : !form.person || !form.rate"
            >
              Сохранить
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-dialog>
  </v-container>
</template>
