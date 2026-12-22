<script setup>
import { computed, inject, ref, watch } from 'vue'
import { fullName } from './school'

const props = defineProps({ report: Boolean })
const { state, api, db, change } = inject('school')
const data = ref(null)
const error = ref('')
const busy = ref(false)
const query = computed(() => new URLSearchParams({ class_id: state.schoolClass, quarter_id: state.quarter }))
watch(query, async (params, _, onCleanup) => {
  let active = true
  onCleanup(() => { active = false })
  data.value = null
  error.value = ''
  if (!state.schoolClass || !state.quarter) return
  try {
    const response = await api(props.report ? 'reports/class/?' + params : 'classes/' + state.schoolClass + '/students/')
    if (active) data.value = response
  } catch (e) {
    if (active) error.value = e.message
  }
}, { immediate: true })

function grade(student) {
  return db.grades.find(g => g.student === student && g.quarter === state.quarter && g.subject === state.subject)
}

async function save(student, input) {
  const previous = grade(student)
  const value = Number(input.value)
  busy.value = true
  error.value = ''
  try {
    await change('grades', previous?.id, value ? { student, quarter: state.quarter, subject: state.subject, value } : undefined)
  } catch (e) {
    input.value = previous?.value ?? ''
    error.value = e.message
  } finally {
    busy.value = false
  }
}

async function download() {
  error.value = ''
  try {
    const file = await api('reports/class.csv?' + query.value, { csv: true })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(file)
    link.download = data.value.class + '-четверть-' + data.value.quarter + '.csv'
    link.click()
    URL.revokeObjectURL(link.href)
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <p v-if="error" role="alert">{{ error }}</p>
  <p v-if="!state.schoolClass || !state.quarter" class="empty">Выберите класс и четверть одного учебного года.</p>
  <template v-else-if="data && report">
    <div class="tools">
      <p>Классный руководитель — {{ data.homeroom_teacher }} · Учеников — {{ data.student_count }}</p>
      <v-btn color="primary" @click="download">Скачать CSV</v-btn>
    </div>
    <div class="sheet">
      <table>
        <thead><tr><th>Ученик</th><th v-for="s in data.subjects" :key="s.id">{{ s.name }}</th></tr></thead>
        <tbody><tr v-for="student in data.students" :key="student.id">
          <td>{{ student.name }}</td><td v-for="(mark,i) in student.grades" :key="i">{{ mark ?? '—' }}</td>
        </tr></tbody>
        <tfoot><tr><th>Средний балл</th><td v-for="s in data.subjects" :key="s.id">{{ s.average ?? '—' }}</td></tr></tfoot>
      </table>
    </div>
    <h2>Средний балл класса — {{ data.class_average ?? '—' }}</h2>
  </template>
  <template v-else-if="data">
    <p class="muted">Оценки сохраняются сразу. Чтобы снять оценку, выберите «Нет оценки».</p>
    <div class="sheet">
      <table>
        <thead><tr><th>Ученик</th><th>Оценка за четверть</th></tr></thead>
        <tbody><tr v-for="s in data.students" :key="s.id">
          <td>{{ fullName(s) }}</td><td>
            <select :aria-label="fullName(s)" :disabled="busy || !state.subject" :value="grade(s.id)?.value ?? ''" @change="save(s.id, $event.target)">
              <option value="">Нет оценки</option>
              <option v-for="n in [2,3,4,5]" :key="n" :value="n">{{ n }}</option>
            </select>
          </td>
        </tr></tbody>
      </table>
      <p v-if="!data.students.length" class="empty">В классе нет учеников</p>
    </div>
  </template>
</template>
