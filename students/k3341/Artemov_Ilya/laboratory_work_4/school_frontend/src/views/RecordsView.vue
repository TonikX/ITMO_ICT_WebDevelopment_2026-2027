<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { errorText, request } from '../api'
import { loadCollections, optionsFor, recordName, relatedCollections, resources } from '../resources'

const key = useRoute().params.resource
const resource = resources[key]
const path = `/api/${key}/`
const labels = Object.fromEntries(resource.fields.map(field => [field.name, field.label]))
const collections = ref({})
const loading = ref(false)
const loaded = ref(false)
const errorMessage = ref('')
const savedMessage = ref('')
const busy = ref(false)
const dialog = ref(false)
const deleting = ref(false)
const selected = ref(null)
const form = ref({})
const formError = ref('')

async function load() {
  errorMessage.value = ''
  loading.value = true
  loaded.value = false
  try {
    collections.value = await loadCollections(relatedCollections(key))
    loaded.value = true
  } catch (error) {
    errorMessage.value = errorText(error)
  } finally {
    loading.value = false
  }
}
onMounted(load)

function open(row, remove = false) {
  selected.value = row
  deleting.value = remove
  form.value = Object.fromEntries(resource.fields.map(field => [field.name, row?.[field.name] ?? null]))
  formError.value = ''
  savedMessage.value = ''
  dialog.value = true
}

function fieldOptions(field) {
  if (!field.resource) return field.options
  const data = collections.value
  let rows = data[field.resource]
  if (field.name === 'quarter' && form.value.school_class) {
    const group = data.classes.find(row => row.id === form.value.school_class)
    if (group) rows = rows.filter(row => row.academic_year === group.academic_year)
  }
  if (key === 'grades' && field.name === 'teaching_assignment' && form.value.enrollment) {
    const enrollment = data.enrollments.find(row => row.id === form.value.enrollment)
    if (enrollment) {
      rows = rows.filter(row => row.school_class === enrollment.school_class && row.quarter === enrollment.quarter)
    }
  }
  return optionsFor(field.resource, data, rows)
}

function setField(name, value) {
  const dependent = name === 'school_class' ? 'quarter' : name === 'enrollment' ? 'teaching_assignment' : null
  form.value[name] = value
  const field = resource.fields.find(item => item.name === dependent)
  if (field && !fieldOptions(field).some(item => item.value === form.value[dependent])) {
    form.value[dependent] = null
  }
}

function display(field, value) {
  if (field.resource) return recordName(field.resource, value, collections.value)
  if (field.options) return field.options.find(option => option.value === value)?.title ?? value
  return value == null || value === '' ? '—' : value
}

async function submit() {
  if (busy.value) return
  formError.value = ''
  const body = {}
  if (!deleting.value) {
    for (const field of resource.fields) {
      const input = form.value[field.name]
      const value = typeof input === 'string' ? input.trim() : input
      if (value == null || value === '') {
        if (!field.optional) {
          formError.value = `Заполните поле «${field.label}».`
          return
        }
        body[field.name] = null
      } else {
        body[field.name] = field.type === 'number' ? Number(value) : value
      }
    }
  }

  busy.value = true
  try {
    const row = selected.value
    if (deleting.value) {
      await request(`${path}${row.id}/`, { method: 'DELETE' })
      savedMessage.value = 'Запись удалена.'
    } else {
      await request(row ? `${path}${row.id}/` : path, { method: row ? 'PATCH' : 'POST', body })
      savedMessage.value = row ? 'Изменения сохранены.' : 'Запись добавлена.'
    }
    dialog.value = false
    await load()
  } catch (error) {
    formError.value = errorText(error, labels)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <nav class="section-nav" aria-label="Данные школы">
    <router-link v-for="(item, slug) of resources" :key="slug" :to="`/school/${slug}`"
      class="section-link" active-class="active">{{ item.title }}</router-link>
  </nav>

  <div class="page-heading">
    <h1>{{ resource.title }}</h1>
    <v-btn color="primary" :disabled="!loaded || busy" @click="open(null)">Добавить запись</v-btn>
  </div>

  <v-alert v-if="savedMessage" type="success" class="mb-4" role="status">{{ savedMessage }}</v-alert>
  <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка записей" />
  <template v-else-if="errorMessage">
    <v-alert type="error" class="form-error mb-3" role="alert">{{ errorMessage }}</v-alert>
    <v-btn @click="load">Повторить запрос</v-btn>
  </template>
  <v-card v-else-if="loaded" rounded="lg" elevation="0" class="surface">
    <v-card-text v-if="!collections[key].length">Записей пока нет.</v-card-text>
    <v-table v-else class="record-table" :aria-label="resource.title">
      <thead>
        <tr>
          <th v-for="field in resource.fields" :key="field.name" scope="col">{{ field.label }}</th>
          <th scope="col">Действия</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in collections[key]" :key="row.id">
          <td v-for="field in resource.fields" :key="field.name">{{ display(field, row[field.name]) }}</td>
          <td>
            <v-btn variant="text" color="primary" size="small" @click="open(row)">Изменить</v-btn>
            <v-btn variant="text" color="error" size="small" @click="open(row, true)">Удалить</v-btn>
          </td>
        </tr>
      </tbody>
    </v-table>
  </v-card>

  <v-dialog v-model="dialog" :max-width="deleting ? 440 : 720" :persistent="busy"
    aria-labelledby="record-dialog-title">
    <v-card rounded="xl">
      <form @submit.prevent="submit">
        <v-card-title id="record-dialog-title" class="pa-5">
          {{ deleting ? 'Удалить запись?' : selected ? 'Изменение записи' : 'Новая запись' }}
        </v-card-title>
        <v-card-text class="px-5 pt-0">
          <p v-if="deleting">Удалить запись №{{ selected.id }}? Связанные данные обрабатываются по правилам школьного API.</p>
          <div v-else class="field-grid">
            <template v-for="field in resource.fields" :key="field.name">
              <v-select v-if="field.resource || field.options" :model-value="form[field.name]"
                :label="field.label" :items="fieldOptions(field)" :clearable="field.optional"
                :disabled="busy" no-data-text="Нет доступных значений" @update:model-value="setField(field.name, $event)" />
              <v-text-field v-else v-model="form[field.name]" :label="field.label" :type="field.type || 'text'"
                :min="field.min" :maxlength="field.maxlength" :required="!field.optional"
                :persistent-placeholder="field.type === 'date'" :disabled="busy" />
            </template>
          </div>
          <v-alert v-if="formError" type="error" class="form-error mt-2" role="alert">{{ formError }}</v-alert>
        </v-card-text>
        <v-card-actions class="px-5 pb-5">
          <v-btn variant="text" :disabled="busy" @click="dialog = false">Отмена</v-btn>
          <v-btn type="submit" variant="flat" :color="deleting ? 'error' : 'primary'" :loading="busy">
            {{ deleting ? 'Подтвердить удаление' : 'Сохранить' }}
          </v-btn>
        </v-card-actions>
      </form>
    </v-card>
  </v-dialog>
</template>
