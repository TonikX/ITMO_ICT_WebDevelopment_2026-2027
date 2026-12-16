<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errorText, request } from '../api'
import { loadCollections, optionsFor, personLabel, personName, schoolYear, weekdays } from '../resources'
import ResultTable from '../components/ResultTable.vue'
import StudentGradeDialog from '../components/StudentGradeDialog.vue'
const reports = {
  lesson: { title: 'Урок по времени', group: true, schedule: true },
  'subject-teachers': { title: 'Число учителей по предметам' },
  'similar-teachers': { title: 'Учителя с тем же набором предметов', group: true },
  'class-students': { title: 'Численность классов' },
  classrooms: { title: 'Количество кабинетов', noQuarter: true },
  'teacher-subjects': { title: 'Предметы и классы учителя', teacher: true },
  'student-grades': { title: 'Оценки ученика', student: true },
  students: { title: 'Состав класса', group: true },
}
const route = useRoute()
const router = useRouter()
const initialStudent = route.query.student
const initialTeacher = route.query.teacher
const initialGroup = route.query.group
const report = ref(initialStudent ? 'student-grades' : initialTeacher ? 'teacher-subjects' : initialGroup ? 'students' : 'lesson')
const gradeDialog = ref(null)
const student = ref(null)
const gradePeriod = ref(null)
const group = ref(null)
const teacher = ref(null)
const day = ref(1)
const number = ref(1)
const collections = ref(null)
const result = ref(null)
const loading = ref(false)
const busy = ref(false)
const loadError = ref('')
const errorMessage = ref('')
const config = computed(() => reports[report.value])
const reportOptions = Object.entries(reports).map(([value, { title }]) => ({ value, title }))
const resultQuarter = computed(() => result.value?.quarter ?? collections.value?.quarters.find(
  row => row.id === result.value?.teaching_assignment?.quarter,
))
const groupOptions = computed(() => {
  if (!collections.value) return []
  const rows = collections.value.classes
  const quarter = collections.value.quarters.find(row => row.id === gradePeriod.value)
  return optionsFor('classes', collections.value, quarter
    ? rows.filter(row => row.academic_year === quarter.academic_year) : rows)
})

watch(groupOptions, options => {
  if (!options.some(option => option.value === group.value)) group.value = null
})
watch([report, student, teacher, group], () => {
  const query = {}
  if (config.value.student && student.value) query.student = student.value
  if (config.value.teacher && teacher.value) query.teacher = teacher.value
  if (report.value === 'students' && group.value) query.group = group.value
  router.replace({ query })
})
watch([report, gradePeriod, group, teacher, student, day, number], () => {
  result.value = null
  errorMessage.value = ''
})

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    collections.value = await loadCollections(['classes', 'quarters', 'teachers', 'students'])
    if (initialTeacher || initialGroup) {
      const field = initialTeacher ? teacher : group
      const rows = initialTeacher ? collections.value.teachers : collections.value.classes
      field.value = rows.find(row => String(row.id) === (initialTeacher || initialGroup))?.id
      if (field.value == null) {
        errorMessage.value = initialTeacher ? 'Учитель не найден.' : 'Класс не найден.'
        return
      }
      await run()
    } else if (initialStudent) {
      student.value = collections.value.students.find(row => String(row.id) === initialStudent)?.id
      if (student.value == null) {
        errorMessage.value = 'Ученик не найден.'
        return
      }
      await run()
    }
  } catch (error) {
    loadError.value = errorText(error)
  } finally {
    loading.value = false
  }
}
onMounted(load)

async function run() {
  if (busy.value) return
  result.value = null
  errorMessage.value = ''
  if (config.value.group && group.value == null) {
    errorMessage.value = 'Выберите класс.'
    return
  }
  if (config.value.teacher && teacher.value == null) {
    errorMessage.value = 'Выберите учителя.'
    return
  }
  if (config.value.student && student.value == null) {
    errorMessage.value = 'Выберите ученика.'
    return
  }
  if (config.value.schedule && day.value == null) {
    errorMessage.value = 'Выберите день недели.'
    return
  }

  const query = {}
  if (!config.value.noQuarter) query.quarter = gradePeriod.value
  if (report.value === 'lesson' || report.value === 'similar-teachers') query.school_class = group.value
  if (config.value.schedule) {
    query.weekday = day.value
    query.lesson_number = number.value
  }

  let path = `/api/analytics/${report.value}/`
  if (report.value === 'teacher-subjects') path = `/api/teachers/${teacher.value}/subjects/`
  if (config.value.student) path = `/api/students/${student.value}/grades/`
  if (report.value === 'students') path = `/api/classes/${group.value}/students/`
  busy.value = true
  try {
    result.value = await request(path, { query })
  } catch (error) {
    if (error.status === 404 && report.value === 'lesson') {
      errorMessage.value = 'В это время урок для выбранного класса не найден.'
    } else if (error.status === 404 && report.value === 'similar-teachers') {
      errorMessage.value = 'Не найдено назначение по информатике для выбранного класса и четверти.'
    } else {
      errorMessage.value = errorText(error, { school_class: 'Класс', quarter: 'Четверть', lesson_number: 'Номер урока' })
    }
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="page-heading"><h1>Аналитика</h1></div>
  <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка справочников" />
  <template v-else-if="loadError">
    <v-alert type="error" class="mb-3" role="alert">{{ loadError }}</v-alert>
    <v-btn @click="load">Повторить запрос</v-btn>
  </template>
  <template v-else-if="collections">
    <v-card rounded="sm" elevation="0" class="surface mb-5">
      <v-card-text class="pa-5">
        <form @submit.prevent="run">
          <div class="field-grid">
            <v-select v-model="report" label="Запрос" :items="reportOptions" :disabled="busy" />
            <v-autocomplete v-if="config.student" v-model="student" label="Ученик"
              :items="collections.students" item-value="id" :item-title="personLabel"
              clearable :disabled="busy" no-data-text="Ученики не найдены" />
            <v-select v-if="!config.noQuarter" v-model="gradePeriod" label="Четверть"
              :items="optionsFor('quarters', collections)" clearable :placeholder="config.student ? 'Все четверти' : 'Текущая четверть'"
              persistent-placeholder :disabled="busy" no-data-text="Четвертей пока нет" />
            <v-select v-if="config.group" v-model="group" label="Класс" :items="groupOptions"
              :disabled="busy" no-data-text="Нет классов для выбранной четверти" />
            <v-select v-if="config.teacher" v-model="teacher" label="Учитель"
              :items="optionsFor('teachers', collections)" :disabled="busy" no-data-text="Учителей пока нет" />
            <v-select v-if="config.schedule" v-model="day" label="День недели" :items="weekdays" :disabled="busy" />
            <v-text-field v-if="config.schedule" v-model="number" label="Номер урока" type="number" min="1"
              :disabled="busy" required />
          </div>
          <v-btn type="submit" color="primary" :loading="busy">Показать результат</v-btn>
        </form>
        <v-alert v-if="errorMessage" type="error" class="form-error mt-4" role="alert">{{ errorMessage }}</v-alert>
      </v-card-text>
    </v-card>

    <v-card v-if="result" rounded="sm" elevation="0" class="surface">
      <v-card-text class="pa-5">
        <p v-if="resultQuarter" class="mb-4">
          {{ schoolYear(resultQuarter.academic_year) }}, четверть {{ resultQuarter.number }}
        </p>
        <dl v-if="report === 'lesson'" class="detail-grid">
          <dt>Класс</dt><dd>{{ result.teaching_assignment.school_class.label }}</dd>
          <dt>Предмет</dt><dd>{{ result.teaching_assignment.subject.name }}</dd>
          <dt>Кабинет</dt><dd>{{ result.classroom.number }}</dd>
          <dt>Закреплённый учитель</dt><dd>{{ personName(result.teaching_assignment.teacher) }}</dd>
          <dt>Кто проводит урок</dt><dd>{{ personName(result.effective_teacher) }}</dd>
        </dl>
        <result-table v-else-if="report === 'subject-teachers'" title="Учителя по предметам"
          :headers="['Предмет', 'Число учителей']"
          :rows="result.subjects.map(row => [row.name, row.teacher_count])" />
        <template v-else-if="report === 'similar-teachers'">
          <p>Учитель информатики — {{ personName(result.source_teacher) }}</p>
          <p class="mb-4">Предметы — {{ result.subjects.map(row => row.name).join(', ') }}</p>
          <result-table title="Учителя с тем же набором предметов" :headers="['Учитель']"
            :rows="result.teachers.map(row => [personLabel(row)])" />
        </template>
        <result-table v-else-if="report === 'class-students'" title="Численность классов"
          :headers="['Класс', 'Мальчики', 'Девочки', 'Всего']"
          :rows="result.classes.map(row => [row.label, row.boys, row.girls, row.student_count])" />
        <result-table v-else-if="report === 'classrooms'" title="Количество кабинетов"
          :headers="['Для базовых дисциплин', 'Для профильных дисциплин', 'Всего']"
          :rows="[[result.basic, result.profile, result.total]]" />
        <template v-else-if="report === 'teacher-subjects'">
          <p class="mb-4">{{ personName(result.teacher) }}</p>
          <result-table title="Назначения учителя" :headers="['Предмет', 'Класс']"
            :rows="result.assignments.map(row => [row.subject.name, row.school_class.label])" />
        </template>
        <template v-else-if="config.student">
          <result-table v-if="result.grades.length" :title="`Оценки ученика: ${personName(result.student)}`"
            :headers="['Учебный год', 'Четверть', 'Предмет', 'Оценка']"
            :rows="result.grades.map(row => [schoolYear(row.quarter.academic_year), row.quarter.number, row.subject.name, row.value])">
            <template #actions="{ index }">
              <v-btn variant="text" color="primary" size="small" @click="gradeDialog.edit(result.grades[index])">Изменить</v-btn>
              <v-btn variant="text" color="error" size="small" @click="gradeDialog.edit(result.grades[index], true)">Удалить</v-btn>
            </template>
          </result-table>
          <p v-else>{{ personName(result.student) }}. {{ gradePeriod ? 'За выбранную четверть оценок нет.' : 'Оценок пока нет.' }}</p>
          <student-grade-dialog ref="gradeDialog" :student="result.student"
            :quarter="gradePeriod" :collections="collections" @saved="run" />
        </template>
        <result-table v-else title="Состав класса" :headers="['Ученик', 'Пол']"
          :rows="result.enrollments.map(({ student }) => [personLabel(student), student.sex === 'm' ? 'Мальчик' : 'Девочка'])" />
      </v-card-text>
    </v-card>
  </template>
</template>
