<script setup>
import { reactive, ref } from 'vue'
import { api } from '../api.js'
import { displayName, labels, names, relations } from '../resources.js'
import { useLoad } from '../useLoad.js'
import LoadState from './LoadState.vue'

const props = defineProps({
  resource: { type: String, required: true },
  row: Object,
  fixed: { type: Object, default: () => ({}) },
  filters: { type: Object, default: () => ({}) },
})
const emit = defineEmits(['close', 'saved'])
const values = reactive({})
const initial = {}
const busy = ref(false)
const error = ref('')
const textAreas = new Set(['description', 'care_notes', 'contents', 'equipment'])
const numeric = new Set(['integer', 'float', 'decimal'])
const types = { date: 'date', datetime: 'datetime-local', email: 'email' }

function localDateTime(value) {
  const date = new Date(value)
  return new Date(date - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

const { data: fields, error: loadError, loading, reload } = useLoad(async () => {
  const metadata = await api(props.resource + '/', { method: 'OPTIONS' })
  const schema = metadata.actions?.POST
  if (!schema) throw new Error('Сервер не предоставил описание полей.')
  const relationRows = new Map()
  const editable = Object.entries(schema).filter(([name, spec]) => !spec.read_only && !(name in props.fixed))
  await Promise.all(editable.filter(([name]) => relations[name]).map(([name]) => {
    const path = relations[name]
    if (!relationRows.has(path)) relationRows.set(path, api(path + '/'))
    return relationRows.get(path)
  }))
  return Promise.all(editable.map(async ([name, spec]) => {
    const relation = relations[name]
    let items = spec.choices?.map(choice => ({ title: choice.display_name, value: choice.value }))
    if (relation) {
      const records = await relationRows.get(relation)
      const allowed = props.filters[name] ? records.filter(props.filters[name]) : records
      items = allowed.map(record => ({ title: displayName(record), value: record.id }))
    }
    const value = props.row?.[name]
    values[name] = spec.type === 'boolean' ? Boolean(value)
      : spec.type === 'datetime' && value ? localDateTime(value) : (value ?? (items ? null : ''))
    initial[name] = values[name]
    return { name, spec, relation, items }
  }))
})

async function save() {
  error.value = ''
  const body = props.row ? {} : { ...props.fixed }
  for (const { name, spec, relation, items } of fields.value) {
    const value = values[name]
    if (props.row && value === initial[name]) continue
    if (spec.required && (value === '' || value === null)) {
      error.value = 'Заполните поле «' + (labels[name] || spec.label) + '».'
      return
    }
    if (!props.row && (value === '' || value === null)) continue
    if (spec.type === 'datetime' && value) body[name] = new Date(value).toISOString()
    else if ((value === '' || value === null) && (relation || numeric.has(spec.type)
      || spec.type === 'date' || spec.type === 'datetime')) body[name] = null
    else body[name] = items && value === null ? '' : value
  }
  if (props.row && !Object.keys(body).length) {
    emit('saved', props.row)
    return
  }

  busy.value = true
  const path = props.resource + '/' + (props.row ? props.row.id + '/' : '')
  try {
    const result = await api(path, { method: props.row ? 'PATCH' : 'POST', body })
    emit('saved', result)
  } catch (failure) {
    error.value = failure.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <v-dialog :model-value="true" :persistent="busy" max-width="720"
    aria-labelledby="record-heading" @update:model-value="!$event && emit('close')">
    <v-card class="dialog-card">
      <h2 id="record-heading">{{ row ? 'Изменить запись' : 'Добавить запись' }}</h2>
      <p class="muted mb-4">{{ names[resource] }}</p>
      <LoadState :loading="loading" :error="loadError" @retry="reload" />
      <form v-if="fields" @submit.prevent="save">
        <div class="fields">
          <div v-for="{ name, spec, items } in fields" :key="name" :class="{ 'wide-field': textAreas.has(name) }">
            <v-select v-if="items" v-model="values[name]" :label="labels[name] || spec.label" :items="items"
              :clearable="!spec.required" hide-details="auto" />
            <v-checkbox v-else-if="spec.type === 'boolean'" v-model="values[name]" :label="labels[name] || spec.label" hide-details />
            <v-textarea v-else-if="textAreas.has(name)" v-model="values[name]" :label="labels[name] || spec.label"
              :maxlength="spec.max_length" :required="spec.required" hide-details="auto" />
            <v-text-field v-else v-model="values[name]" :label="labels[name] || spec.label"
              :type="types[spec.type] || (numeric.has(spec.type) ? 'number' : 'text')"
              :step="spec.type === 'integer' ? 1 : 'any'" :required="spec.required"
              :maxlength="spec.max_length" hide-details="auto" />
          </div>
        </div>
        <v-alert v-if="error" type="error" variant="tonal" class="mt-4">{{ error }}</v-alert>
        <div class="dialog-actions">
          <v-btn variant="text" :disabled="busy" @click="emit('close')">Отмена</v-btn>
          <v-btn color="primary" type="submit" :loading="busy">Сохранить</v-btn>
        </div>
      </form>
      <div v-else class="dialog-actions"><v-btn variant="text" @click="emit('close')">Закрыть</v-btn></div>
    </v-card>
  </v-dialog>
</template>
