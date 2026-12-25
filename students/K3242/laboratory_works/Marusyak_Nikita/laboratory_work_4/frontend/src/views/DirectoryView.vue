<script setup>
import DirectoryFields from '../components/DirectoryFields.vue'
import { ref, computed, watch } from 'vue'
import api from '../services/api'
import { directories } from '../config/directories'

const props = defineProps({
  kind: String,
})

const config = computed(() => directories[props.kind])
const items = ref([])
const search = ref('')
const dialog = ref(false)
const editingId = ref(null)
const form = ref({})
const error = ref('')
const loading = ref(false)
const canWrite = ref(false)

const headers = computed(() => [
  ...config.value.fields,
  ...(props.kind === 'agents'
    ? [{ title: 'Договоры', key: 'contracts', sortable: false }]
    : []),
  ...(canWrite.value ? [{ title: 'Действия', key: 'actions', sortable: false }] : []),
])

function showError(e) {
  error.value = e.response?.data
    ? Object.values(e.response.data).flat().join(' ')
    : 'Ошибка соединения с сервером'
}

async function load() {
  error.value = ''
  loading.value = true

  try {
    canWrite.value = false

    if (config.value.directorOnly) {
      const role = await api.get('/api/me/permissions/')
      canWrite.value = role.data.is_staff
    } else {
      canWrite.value = true
    }

    const response = await api.get(config.value.endpoint)
    items.value = response.data.results ?? response.data
  } catch (e) {
    showError(e)
  } finally {
    loading.value = false
  }
}

function add() {
  error.value = ''
  editingId.value = null

  form.value = Object.fromEntries(
    config.value.fields.map(field => [field.key, ''])
  )

  dialog.value = true
}

function edit(item) {
  error.value = ''
  editingId.value = item.id

  form.value = Object.fromEntries(
    config.value.fields.map(field => [
      field.key,
      item[field.key],
    ])
  )

  dialog.value = true
}

async function save() {
  error.value = ''

  if (config.value.fields.some(field =>
    form.value[field.key] === '' ||
    form.value[field.key] == null
  )) {
    error.value = 'Заполните все поля'
    return
  }

  loading.value = true

  try {
    if (editingId.value !== null) {
      await api.patch(
        `${config.value.endpoint}${editingId.value}/`,
        form.value
      )
    } else {
      await api.post(config.value.endpoint, form.value)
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
  if (!confirm('Удалить эту запись?')) return

  try {
    await api.delete(`${config.value.endpoint}${item.id}/`)
    await load()
  } catch (e) {
    showError(e)
  }
}

watch(() => props.kind, () => {
  items.value = []
  search.value = ''
  dialog.value = false
  load()
}, { immediate: true })
</script>

<template>
  <v-container class="py-8">
    <div class="d-flex align-center justify-space-between mb-6">
      <h1>{{ config.title }}</h1>

      <v-btn
        color="indigo-darken-4"
        v-if="canWrite"
        prepend-icon="mdi-plus"
        @click="add"
      >
        Добавить
      </v-btn>
    </div>

    <v-alert v-if="error && !dialog" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card>
      <v-card-text>
        <v-text-field
          v-model="search"
          label="Поиск"
          prepend-inner-icon="mdi-magnify"
          variant="outlined"
          hide-details
          clearable
        />
      </v-card-text>

      <v-data-table
        :headers="headers"
        :items="items"
        :search="search"
        :loading="loading"
        no-data-text="Нет записей"
      >
        <template #item.contracts="{ item }">
          <v-btn
            v-if="kind === 'agents'"
            variant="text"
            color="primary"
            :to="`/agents/${item.id}/contracts`"
          >
            Просмотреть
          </v-btn>
        </template>

        <template #item.actions="{ item }">
          <v-btn
            icon="mdi-pencil"
            variant="text"
            color="primary"
            @click="edit(item)"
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
        <v-card-title>
          {{ editingId !== null ? 'Редактирование' : 'Добавление' }}
        </v-card-title>

        <v-card-text>
          <v-alert v-if="error" type="error" class="mb-4">
            {{ error }}
          </v-alert>

          <v-form @submit.prevent="save">
            <DirectoryFields v-model="form" :fields="config.fields" />

            <v-btn variant="text" @click="dialog = false">
              Отмена
            </v-btn>

            <v-btn
              type="submit"
              color="indigo-darken-4"
              :loading="loading"
            >
              Сохранить
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-dialog>
  </v-container>
</template>
