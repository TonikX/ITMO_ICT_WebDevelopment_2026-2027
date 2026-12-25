<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../services/api'

const items = ref([])
const agents = ref([])
const isDirector = ref(false)
const dialog = ref(false)
const mode = ref('hire')
const form = ref({})
const error = ref('')
const loading = ref(false)

const today = new Date().toISOString().slice(0, 10)

const titles = {
  hire: 'Приём агента на работу',
  edit: 'Редактирование договора',
  fire: 'Увольнение агента',
}

const headers = computed(() => [
  { title: 'Номер договора', key: 'number' },
  { title: 'Агент', key: 'agent_name' },
  { title: 'Дата подписания', key: 'signed_at' },
  { title: 'Начало работы', key: 'start_date' },
  { title: 'Окончание работы', key: 'end_date_label' },
  ...(isDirector.value
    ? [{ title: 'Действия', key: 'actions', sortable: false }]
    : []),
])

const rows = computed(() => items.value.map(item => ({
  ...item,
  agent_name: agents.value.find(a => a.id === item.agent)?.full_name
    ?? item.agent,
  end_date_label: item.end_date || 'Бессрочный',
})))

function showError(e) {
  error.value = e.response?.data
    ? Object.values(e.response.data).flat().join(' ')
    : 'Ошибка соединения с сервером'
}

async function load() {
  loading.value = true

  try {
    const [contracts, agentList, role] = await Promise.all([
      api.get('/api/employment-contracts/'),
      api.get('/api/agents/'),
      api.get('/api/me/permissions/'),
    ])

    items.value = contracts.data.results ?? contracts.data
    agents.value = agentList.data.results ?? agentList.data
    isDirector.value = role.data.is_staff
  } catch (e) {
    showError(e)
  } finally {
    loading.value = false
  }
}

function open(type, item = null) {
  error.value = ''
  mode.value = type

  if (type === 'edit') {
    form.value = {
      id: item.id,
      number: item.number,
      agent: item.agent,
      signed_at: item.signed_at,
      start_date: item.start_date,
      end_date: item.end_date,
    }
  } else {
    form.value = {
      agent: null,
      number: '',
      signed_at: today,
      start_date: today,
      end_date: null,
      date: today,
    }
  }

  dialog.value = true
}

async function save() {
  error.value = ''
  loading.value = true

  try {
    if (mode.value === 'fire') {
      await api.post(`/api/agents/${form.value.agent}/fire/`, {
        date: form.value.date,
      })
    } else {
      const data = {
        number: form.value.number,
        agent: form.value.agent,
        signed_at: form.value.signed_at,
        start_date: form.value.start_date,
        end_date: form.value.end_date || null,
      }

      if (mode.value === 'edit') {
        await api.patch(
          `/api/employment-contracts/${form.value.id}/`,
          data
        )
      } else {
        await api.post(`/api/agents/${form.value.agent}/hire/`, data)
      }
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
  if (!confirm('Удалить трудовой договор?')) return

  try {
    await api.delete(`/api/employment-contracts/${item.id}/`)
    await load()
  } catch (e) {
    showError(e)
  }
}

onMounted(load)
</script>

<template>
  <v-container class="py-8">
    <h1 class="mb-6">Трудовые договоры</h1>

    <div v-if="isDirector" class="d-flex flex-wrap ga-3 mb-6">
      <v-btn
        color="indigo-darken-4"
        prepend-icon="mdi-account-plus"
        @click="open('hire')"
      >
        Принять на работу
      </v-btn>

      <v-btn
        color="error"
        variant="outlined"
        prepend-icon="mdi-account-minus"
        @click="open('fire')"
      >
        Уволить агента
      </v-btn>
    </div>

    <v-alert v-if="error && !dialog" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card>
      <v-data-table
        :headers="headers"
        :items="rows"
        :loading="loading"
        no-data-text="Нет трудовых договоров"
      >
        <template #item.actions="{ item }">
          <v-btn
            icon="mdi-pencil"
            variant="text"
            color="primary"
            @click="open('edit', item)"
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

    <v-dialog v-model="dialog" max-width="550">
      <v-card class="pa-4">
        <v-card-title>{{ titles[mode] }}</v-card-title>

        <v-card-text>
          <v-alert v-if="error" type="error" class="mb-4">
            {{ error }}
          </v-alert>

          <v-form @submit.prevent="save">
            <v-select
              v-model="form.agent"
              :items="agents"
              item-title="full_name"
              item-value="id"
              label="Страховой агент"
              variant="outlined"
              :disabled="mode === 'edit'"
              required
            />

            <template v-if="mode === 'fire'">
              <v-text-field
                v-model="form.date"
                label="Дата увольнения"
                type="date"
                variant="outlined"
                required
              />
            </template>

            <template v-else>
              <v-text-field
                v-model="form.number"
                label="Номер договора"
                variant="outlined"
                required
              />

              <v-text-field
                v-model="form.signed_at"
                label="Дата подписания"
                type="date"
                variant="outlined"
                required
              />

              <v-text-field
                v-model="form.start_date"
                label="Начало работы"
                type="date"
                variant="outlined"
                required
              />

              <v-text-field
                v-model="form.end_date"
                label="Окончание работы (необязательно)"
                type="date"
                variant="outlined"
              />
            </template>

            <v-btn variant="text" @click="dialog = false">
              Отмена
            </v-btn>

            <v-btn
              type="submit"
              :color="mode === 'fire' ? 'error' : 'indigo-darken-4'"
              :loading="loading"
              :disabled="!form.agent ||
                (mode === 'fire' ? !form.date :
                  !form.number || !form.signed_at || !form.start_date)"
            >
              {{ mode === 'fire' ? 'Уволить' : 'Сохранить' }}
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-dialog>
  </v-container>
</template>
