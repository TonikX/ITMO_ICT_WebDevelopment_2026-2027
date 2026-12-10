<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api'
import { getApiError } from '../utils/apiErrors'

// properties - входные параметры компонента

const props = defineProps({
  title: {
    type: String,
    required: true,
  },
  endpoint: {
    type: String,
    required: true,
  },
  fields: {
    type: Array,
    required: true,
  },
})

// данные таблицы и поиска
const rows = ref([]) // исходные данные таблицы
const options = ref({})
const search = ref('')

// состояния интерфейся
const loading = ref(false)
const ready = ref(false)
const busy = ref(false)
const error = ref('')
const formError = ref('')
const success = ref('')

// состояние диалогового  окна
const dialog = ref(false)
const editingId = ref(null)
const form = ref({})

// формируем заголовки таблицы (колонки)
// computed - вычисляемое реактивное значение (оно зависит от
// других реактивных значений и автоматически пересчитывается)
const headers = computed(() => [
  ...props.fields.map(field => ({
    title: field.label,
    key: field.key,
  })),
  {
    title: 'Действия',
    key: 'actions',
    sortable: false,
  },
])

// получение данных
async function loadData() {
  loading.value = true
  ready.value = false
  error.value = ''

  try {
    const relatedFields = props.fields.filter(
      field => field.source
    )

    const [response, ...relatedResponses] = await Promise.all([
      api.get(props.endpoint),
      ...relatedFields.map(field => api.get(field.source)),
    ])

    rows.value = response.data

    const newOptions = {}

    relatedFields.forEach((field, index) => {
      newOptions[field.key] = relatedResponses[index].data
    })

    options.value = newOptions
    ready.value = true
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    loading.value = false
  }
}

// получение названия связанного объекта по id
function getOptionName(field, id) {
  const items = options.value[field.key] ?? []
  const item = items.find(option => option.id === id)

  return item?.name ?? `#${id}`
}

// преобразование данных для отображения в таблице
const tableRows = computed(() => {
  return rows.value.map(row => {
    const result = { id: row.id }

    for (const field of props.fields) {
      const value = row[field.key]

      if (field.source && field.multiple) {
        result[field.key] = (value ?? [])
          .map(id => getOptionName(field, id))
          .join(', ')
      } else if (field.source) {
        result[field.key] = getOptionName(field, value)
      } else {
        result[field.key] = value
      }
    }

    return result
  })
})

// открытие формы создания
function openCreate() {
  editingId.value = null
  formError.value = ''

  const initialForm = {}

  for (const field of props.fields) {
    if (field.multiple) {
      initialForm[field.key] = []
    } else if (field.source || field.type === 'number') {
      initialForm[field.key] = null
    } else {
      initialForm[field.key] = ''
    }
  }

  form.value = initialForm
  dialog.value = true
}

// открытие формы редактирования
function openEdit(id) {
  const row = rows.value.find(item => item.id === id)

  if (!row) return

  editingId.value = id
  formError.value = ''

  const initialForm = {}

  for (const field of props.fields) {
    const value = row[field.key]

    initialForm[field.key] = Array.isArray(value)
      ? [...value]
      : value
  }

  form.value = initialForm
  dialog.value = true
}

// сохранение записи
async function save() {
  formError.value = ''
  success.value = ''

  const payload = {}

  for (const field of props.fields) {
    let value = form.value[field.key]

    if (
      value == null ||
      (typeof value === 'string' && !value.trim()) ||
      (Array.isArray(value) && value.length === 0)
    ) {
      formError.value = `Заполните поле «${field.label}»`
      return
    }

    if (field.type === 'number') {
      value = Number(value)

      if (
        !Number.isInteger(value) ||
        value < field.min ||
        value > field.max
      ) {
        formError.value =
          `${field.label}: допустимы целые числа ` +
          `от ${field.min} до ${field.max}`

        return
      }
    }

    if (typeof value === 'string') {
      value = value.trim()
    }

    payload[field.key] = value
  }

  busy.value = true

  try {
    if (editingId.value === null) {
      await api.post(props.endpoint, payload)
      success.value = 'Запись успешно создана'
    } else {
      await api.patch(
        `${props.endpoint}${editingId.value}/`,
        payload
      )

      success.value = 'Запись успешно изменена'
    }

    dialog.value = false
    await loadData()
  } catch (e) {
    formError.value = getApiError(e)
  } finally {
    busy.value = false
  }
}

// удаление записи
async function remove(id) {
  const confirmed = window.confirm(
    'Вы действительно хотите удалить эту запись?'
  )

  if (!confirmed) return

  busy.value = true
  error.value = ''
  success.value = ''

  try {
    await api.delete(`${props.endpoint}${id}/`)

    success.value = 'Запись успешно удалена'
    await loadData()
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    busy.value = false
  }
}

onMounted(loadData)
</script>

<template>
  <v-card>
    <v-card-title>{{ title }}</v-card-title>

    <v-card-text>
      <v-alert
        v-if="error"
        type="error"
        class="mb-4"
        style="white-space: pre-line"
      >
        {{ error }}
      </v-alert>

      <v-alert
        v-if="success"
        type="success"
        class="mb-4"
      >
        {{ success }}
      </v-alert>

      <div class="d-flex flex-wrap ga-3 mb-4">
        <v-text-field
          v-model="search"
          label="Поиск"
          prepend-inner-icon="mdi-magnify"
          variant="outlined"
          density="compact"
          hide-details
          clearable
        />

        <v-btn
          color="primary"
          prepend-icon="mdi-plus"
          :disabled="!ready || busy"
          @click="openCreate"
        >
          Добавить
        </v-btn>

        <v-btn
          icon="mdi-refresh"
          variant="text"
          :disabled="loading || busy"
          @click="loadData"
        />
      </div>

      <v-data-table
        :headers="headers"
        :items="tableRows"
        :search="search"
        :loading="loading"
        :items-per-page="10"
        item-value="id"
        no-data-text="Нет записей"
        hover
      >
        <template #item.actions="{ item }">
          <div class="d-flex">
            <v-btn
              icon="mdi-pencil"
              color="primary"
              variant="text"
              size="small"
              :disabled="!ready || busy"
              @click="openEdit(item.id)"
            />

            <v-btn
              icon="mdi-delete"
              color="error"
              variant="text"
              size="small"
              :disabled="!ready || busy"
              @click="remove(item.id)"
            />
          </div>
        </template>
      </v-data-table>
    </v-card-text>

    <v-dialog
      v-model="dialog"
      max-width="600"
      :persistent="busy"
    >
      <v-card class="pa-4">
        <v-card-title>
          {{ editingId === null
            ? 'Добавление записи'
            : 'Редактирование записи' }}
        </v-card-title>

        <v-card-text>
          <v-alert
            v-if="formError"
            type="error"
            class="mb-4"
            style="white-space: pre-line"
          >
            {{ formError }}
          </v-alert>

          <v-form @submit.prevent="save">
            <template
              v-for="field in fields"
              :key="field.key"
            >
              <v-select
                v-if="field.source"
                v-model="form[field.key]"
                :label="field.label"
                :items="options[field.key] ?? []"
                :multiple="!!field.multiple"
                :chips="!!field.multiple"
                item-title="name"
                item-value="id"
                variant="outlined"
                :disabled="busy"
              />

              <v-textarea
                v-else-if="field.type === 'textarea'"
                v-model="form[field.key]"
                :label="field.label"
                variant="outlined"
                :disabled="busy"
              />

              <v-text-field
                v-else
                v-model="form[field.key]"
                :label="field.label"
                :type="field.type ?? 'text'"
                :min="field.min"
                :max="field.max"
                variant="outlined"
                :disabled="busy"
              />
            </template>

            <div class="d-flex justify-end ga-2">
              <v-btn
                variant="text"
                :disabled="busy"
                @click="dialog = false"
              >
                Отмена
              </v-btn>

              <v-btn
                type="submit"
                color="primary"
                :loading="busy"
              >
                Сохранить
              </v-btn>
            </div>
          </v-form>
        </v-card-text>
      </v-card>
    </v-dialog>
  </v-card>
</template>
