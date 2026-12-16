<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { errorText, request } from '../api'
import { loadCollections, optionsFor, personLabel, personName, schoolYear } from '../resources'

const collections = ref(null)
const initialGroup = useRoute().query.group
const group = ref(null)
const quarter = ref(null)
const data = ref(null)
const loading = ref(false)
const querying = ref(false)
const downloading = ref(false)
const loadError = ref('')
const errorMessage = ref('')
const formatAverage = new Intl.NumberFormat('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
const average = value => value == null ? '—' : formatAverage.format(value)
const quarterOptions = computed(() => {
  if (!collections.value) return []
  const selectedClass = collections.value.classes.find(row => row.id === group.value)
  return optionsFor('quarters', collections.value, selectedClass
    ? collections.value.quarters.filter(row => row.academic_year === selectedClass.academic_year)
    : collections.value.quarters)
})
watch(quarterOptions, options => {
  if (!options.some(option => option.value === quarter.value)) quarter.value = null
})
watch([group, quarter], () => {
  data.value = null
  errorMessage.value = ''
})

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    collections.value = await loadCollections(['classes', 'quarters'])
    if (initialGroup) {
      group.value = collections.value.classes.find(row => String(row.id) === initialGroup)?.id
      if (group.value) await show()
      else errorMessage.value = 'Класс не найден.'
    }
  } catch (error) {
    loadError.value = errorText(error)
  } finally {
    loading.value = false
  }
}
onMounted(load)

async function show() {
  if (querying.value || downloading.value) return
  errorMessage.value = ''
  data.value = null
  if (group.value == null) {
    errorMessage.value = 'Выберите класс.'
    return
  }
  querying.value = true
  try {
    data.value = await request(`/api/classes/${group.value}/performance/`, { query: { quarter: quarter.value } })
  } catch (error) {
    errorMessage.value = errorText(error, { quarter: 'Четверть' })
  } finally {
    querying.value = false
  }
}

async function download() {
  if (downloading.value || !data.value) return
  errorMessage.value = ''
  downloading.value = true
  const { school_class: currentClass, quarter: currentQuarter } = data.value
  try {
    const file = await request(`/api/classes/${currentClass.id}/performance/pdf/`, {
      query: { quarter: currentQuarter.id }, acceptPdf: true,
    })
    const url = URL.createObjectURL(file)
    const link = document.createElement('a')
    link.href = url
    link.download = `class-${currentClass.id}-quarter-${currentQuarter.id}.pdf`
    document.body.append(link)
    link.click()
    link.remove()
    setTimeout(() => URL.revokeObjectURL(url), 30_000)
  } catch (error) {
    errorMessage.value = errorText(error, { quarter: 'Четверть' })
  } finally {
    downloading.value = false
  }
}
</script>

<template>
  <div class="page-heading"><h1>Ведомость успеваемости</h1></div>
  <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка справочников" />
  <template v-else-if="loadError">
    <v-alert type="error" class="mb-3" role="alert">{{ loadError }}</v-alert>
    <v-btn @click="load">Повторить запрос</v-btn>
  </template>
  <template v-else-if="collections">
    <v-card rounded="sm" elevation="0" class="surface mb-5">
      <v-card-text class="pa-5">
        <form @submit.prevent="show">
          <div class="field-grid">
            <v-select v-model="group" label="Класс" :items="optionsFor('classes', collections)"
              :disabled="querying || downloading" no-data-text="Классов пока нет" />
            <v-select v-model="quarter" label="Четверть" :items="quarterOptions" clearable
              placeholder="Текущая четверть" persistent-placeholder :disabled="querying || downloading"
              no-data-text="Нет четвертей для выбранного класса" />
          </div>
          <div class="actions">
            <v-btn type="submit" color="primary" :loading="querying" :disabled="downloading">
              Показать ведомость
            </v-btn>
            <v-btn v-if="data" variant="outlined" color="primary" :loading="downloading" @click="download">
              Скачать PDF
            </v-btn>
          </div>
        </form>
        <v-alert v-if="errorMessage" type="error" class="form-error mt-4" role="alert">{{ errorMessage }}</v-alert>
      </v-card-text>
    </v-card>

    <v-card v-if="data" rounded="sm" elevation="0" class="surface">
      <v-card-text class="pa-5">
        <h2 class="mb-4">{{ data.school_class.label }} · {{ schoolYear(data.quarter.academic_year) }},
          четверть {{ data.quarter.number }}</h2>
        <dl class="detail-grid mb-4">
          <dt>Классный руководитель</dt><dd>{{ personName(data.school_class.class_teacher) }}</dd>
          <dt>Учеников</dt><dd>{{ data.student_count }}</dd>
          <dt>Выставлено оценок</dt><dd>{{ data.grade_count }}</dd>
          <dt>Средний балл класса</dt><dd>{{ average(data.overall_average) }}</dd>
        </dl>
        <p v-if="!data.students.length">В выбранной четверти в классе нет учеников.</p>
        <p v-if="!data.subjects.length">В выбранной четверти классу не назначены предметы.</p>
        <v-table v-if="data.students.length || data.subjects.length" class="record-table" aria-label="Оценки класса">
          <thead>
            <tr>
              <th scope="col">Ученик</th>
              <th v-for="subject in data.subjects" :key="subject.id" scope="col">{{ subject.name }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="student in data.students" :key="student.id">
              <th scope="row">{{ personLabel(student) }}</th>
              <td v-for="subject in data.subjects" :key="subject.id">{{ student.grades[subject.id] ?? '—' }}</td>
            </tr>
          </tbody>
          <tfoot v-if="data.subjects.length">
            <tr>
              <th scope="row">Средний балл по предмету</th>
              <td v-for="subject in data.subjects" :key="subject.id">{{ average(subject.average) }}</td>
            </tr>
          </tfoot>
        </v-table>
      </v-card-text>
    </v-card>
  </template>
</template>
