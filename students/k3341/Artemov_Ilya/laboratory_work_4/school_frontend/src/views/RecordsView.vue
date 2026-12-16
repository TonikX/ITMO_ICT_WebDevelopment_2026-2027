<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { errorText, request } from '../api'
import { loadCollections, recordName, relatedCollections, resources } from '../resources'
import { deletionText, filterFields, filteredRecords } from '../records'
import { assignmentLocked, fieldOptions, lessonSlot, orderedFields, slotProblem } from '../formOptions'
import WeekTable from '../components/WeekTable.vue'
import StudentGradeDialog from '../components/StudentGradeDialog.vue'

const key = useRoute().params.resource
const resource = resources[key]
const path = `/api/${key}/`
const labels = Object.fromEntries(resource.fields.map(field => [field.name, field.label]))
const collections = ref({})
const gradedEnrollments = computed(() => new Set(collections.value.grades?.map(grade => grade.enrollment)))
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

const gradeDialog = ref(null)
const weekly = ref(false)
const filters = ref({})
const search = ref('')
const fields = orderedFields(key)
const filterOptions = computed(() => filterFields(key, collections.value, filters.value, weekly.value))
const rows = computed(() => filteredRecords(key, collections.value, filters.value, search.value))
const locked = computed(() => assignmentLocked(key, selected.value, collections.value))
const slot = computed(() => key === 'lessons' && loaded.value
  ? lessonSlot(collections.value, form.value, selected.value) : null)
const conflict = computed(() => slotProblem(slot.value, form.value, collections.value))

function resetFilters() {
  filters.value = {}
  search.value = ''
}

function toggleWeek() {
  weekly.value = !weekly.value
  const { school_class, quarter } = filters.value
  filters.value = { school_class, quarter }
  search.value = ''
}

function updateFilter(name, value) {
  filters.value[name] = value
  if (name === 'school_class') {
    const quarter = filterOptions.value.find(field => field.name === 'quarter')
    if (quarter && !quarter.items.some(item => item.value === filters.value.quarter)) filters.value.quarter = null
  }
}

async function load() {
  errorMessage.value = ''
  loading.value = true
  loaded.value = false
  try {
    collections.value = await loadCollections(relatedCollections(key))
    for (const field of filterOptions.value) {
      if (!field.items.some(item => item.value === filters.value[field.name])) filters.value[field.name] = null
    }
    loaded.value = true
  } catch (error) {
    errorMessage.value = errorText(error)
  } finally {
    loading.value = false
  }
}
onMounted(load)

function open(row, remove = false) {
  if (key === 'grades') {
    savedMessage.value = ''
    return row ? gradeDialog.value.edit(row, remove) : gradeDialog.value.open()
  }
  selected.value = row
  deleting.value = remove
  form.value = Object.fromEntries(resource.fields.map(field => [field.name, row?.[field.name] ?? null]))
  formError.value = ''
  savedMessage.value = ''
  dialog.value = true
}

function options(field) {
  return fieldOptions(key, field, collections.value, form.value, selected.value, slot.value)
}

function setField(name, value) {
  form.value[name] = value
  formError.value = ''
  // Recheck downstream choices after a class, period or time slot changes.
  for (const field of fields.slice(fields.findIndex(field => field.name === name) + 1)) {
    if (form.value[field.name] != null && (field.resource || field.options) &&
        !options(field).some(item => item.value === form.value[field.name])) {
      form.value[field.name] = null
    }
  }
}

function disabledField(field) {
  if (busy.value || (locked.value && field.name !== 'teacher')) return true
  if (key === 'quarters' && field.name === 'number') return !form.value.academic_year
  if (key === 'enrollments' || key === 'teaching-assignments') {
    if (field.name === 'quarter') return !form.value.school_class
    if (field.name === 'student' || field.name === 'subject') return !form.value.quarter
  }
  return false
}

function emptyOptions(field) {
  if (field.name === 'student' && collections.value.students.length) return 'Все ученики уже зачислены на эту четверть.'
  if (field.name === 'subject' && collections.value.subjects.length) return 'Все предметы уже назначены этому классу.'
  if (field.name === 'classroom') return 'Нет свободных кабинетов.'
  if (field.name === 'actual_teacher' || field.name === 'teacher') return 'Нет доступных преподавателей.'
  if (key === 'quarters' && field.name === 'number') return 'Все четверти этого учебного года уже созданы.'
  if (field.name === 'quarter') return 'Для этого учебного года нет четвертей.'
  return 'Нет доступных значений.'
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
    if (conflict.value) return
    for (const field of fields) {
      if (locked.value && field.name !== 'teacher') continue
      const input = form.value[field.name]
      if (selected.value && input === selected.value[field.name]) continue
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
      if (selected.value && (selected.value[field.name] ?? null) === body[field.name]) delete body[field.name]
    }
    if (!Object.keys(body).length) {
      dialog.value = false
      return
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

  <section class="record-page">
    <div class="page-heading">
      <h1>{{ resource.title }} <small v-if="loaded" aria-hidden="true">{{ rows.length }}</small></h1>
      <div class="actions">
        <v-btn v-if="key === 'lessons'" variant="outlined" color="primary" :aria-pressed="weekly" @click="toggleWeek">
          {{ weekly ? 'Список уроков' : 'Расписание класса' }}
        </v-btn>
        <v-btn color="primary" :disabled="!loaded || busy" @click="open(null)">Добавить запись</v-btn>
      </div>
    </div>

    <div v-if="loaded" class="record-filters mb-4">
      <v-text-field v-if="!weekly" v-model="search" label="Поиск" clearable hide-details />
      <v-autocomplete v-for="field in filterOptions" :key="field.name" :label="field.label"
        :model-value="filters[field.name]" :items="field.items" clearable hide-details
        no-data-text="Нет подходящих записей" @update:model-value="updateFilter(field.name, $event)" />
      <v-btn variant="text" color="primary" @click="resetFilters">Сбросить</v-btn>
    </div>
    <v-alert v-if="savedMessage" type="success" class="mb-4" role="status">{{ savedMessage }}</v-alert>
    <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка записей" />
    <template v-else-if="errorMessage">
      <v-alert type="error" class="form-error mb-3" role="alert">{{ errorMessage }}</v-alert>
      <v-btn @click="load">Повторить запрос</v-btn>
    </template>
    <v-card v-else-if="loaded" rounded="sm" elevation="0" class="surface">
      <v-card-text v-if="weekly && (!filters.school_class || !filters.quarter)">Выберите класс и четверть.</v-card-text>
      <v-card-text v-else-if="!rows.length">{{ collections[key].length ? 'По выбранным условиям записей нет.' : 'Записей пока нет.' }}</v-card-text>
      <week-table v-else-if="weekly" :rows="rows" :collections="collections" />
      <v-table v-else class="record-table records stacked" :aria-label="resource.title">
        <thead>
          <tr>
            <th v-if="key === 'students' || key === 'teachers'" scope="col">№</th>
            <th v-for="field in resource.fields" :key="field.name" scope="col">{{ field.label }}</th>
            <th scope="col">Действия</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in rows" :key="row.id">
            <td v-if="key === 'students' || key === 'teachers'" data-label="№">{{ row.id }}</td>
            <td v-for="field in resource.fields" :key="field.name" :data-label="field.label">{{ display(field, row[field.name]) }}</td>
            <td>
              <v-btn v-if="key === 'teachers'" variant="text" color="primary" size="small"
                :to="{ path: '/analytics', query: { teacher: row.id } }">Предметы и классы</v-btn>
              <template v-if="key === 'classes'">
                <v-btn variant="text" color="primary" size="small"
                  :to="{ path: '/analytics', query: { group: row.id } }">Состав класса</v-btn>
                <v-btn variant="text" color="primary" size="small"
                  :to="{ path: '/performance', query: { group: row.id } }">Ведомость</v-btn>
              </template>
              <v-btn v-if="key === 'students'" variant="text" color="primary" size="small"
                :aria-label="`Оценки: ${resource.label(row)}`"
                :to="{ path: '/analytics', query: { student: row.id } }">Оценки</v-btn>
              <v-btn v-if="key !== 'enrollments' || !gradedEnrollments.has(row.id)"
                variant="text" color="primary" size="small" @click="open(row)">Изменить</v-btn>
              <v-btn variant="text" color="error" size="small" @click="open(row, true)">Удалить</v-btn>
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <student-grade-dialog v-if="key === 'grades'" ref="gradeDialog" :collections="collections" @saved="load" />
  </section>

  <v-dialog v-model="dialog" :max-width="deleting ? 440 : 720" :persistent="busy"
    aria-labelledby="record-dialog-title">
    <v-card rounded="sm">
      <form @submit.prevent="submit">
        <v-card-title id="record-dialog-title" class="pa-5">
          {{ deleting ? 'Удалить запись?' : selected ? 'Изменение записи' : 'Новая запись' }}
        </v-card-title>
        <v-card-text class="px-5 pt-0">
          <p v-if="deleting">{{ deletionText(key, selected, collections) }}</p>
          <p v-if="locked && !deleting" class="mb-4">Есть уроки или оценки. Можно изменить только учителя.</p>
          <div v-if="!deleting" class="field-grid">
            <template v-for="field in fields" :key="field.name">
              <v-select v-if="field.resource || field.options" :model-value="form[field.name]"
                :label="field.label" :items="options(field)" :clearable="field.optional"
                :disabled="disabledField(field)" :no-data-text="emptyOptions(field)" @update:model-value="setField(field.name, $event)" />
              <v-text-field v-else :model-value="form[field.name]" @update:model-value="setField(field.name, $event)" :label="field.label" :type="field.type || 'text'"
                :min="field.min" :maxlength="field.maxlength" :required="!field.optional"
                :persistent-placeholder="field.type === 'date'" :disabled="busy" />
            </template>
          </div>
          <v-alert v-if="!deleting && conflict" type="warning" role="alert">{{ conflict }}</v-alert>
          <v-alert v-if="formError" type="error" class="form-error mt-2" role="alert">{{ formError }}</v-alert>
        </v-card-text>
        <v-card-actions class="px-5 pb-5">
          <v-btn variant="text" :disabled="busy" @click="dialog = false">Отмена</v-btn>
          <v-btn type="submit" :disabled="!deleting && Boolean(conflict)" variant="flat" :color="deleting ? 'error' : 'primary'" :loading="busy">
            {{ deleting ? 'Подтвердить удаление' : 'Сохранить' }}
          </v-btn>
        </v-card-actions>
      </form>
    </v-card>
  </v-dialog>
</template>
