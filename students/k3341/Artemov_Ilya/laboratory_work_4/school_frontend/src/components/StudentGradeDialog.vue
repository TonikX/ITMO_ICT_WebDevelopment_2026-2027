<script setup>
import { computed, ref } from 'vue'
import { errorText, request } from '../api'
import { assignmentsFor, loadCollections, personLabel, recordName, resources } from '../resources'

const props = defineProps({
  student: Object,
  quarter: Number,
  collections: { type: Object, required: true },
})
const emit = defineEmits(['saved'])
const dialog = ref(false)
const busy = ref(false)
const error = ref('')
const data = ref(null)
const enrollment = ref(null)
const assignment = ref(null)
const value = ref(null)
const original = ref(null)
const deleting = ref(false)
const marks = resources.grades.fields.find(field => field.name === 'value').options
const title = computed(() => deleting.value ? 'Удалить оценку?' : original.value ? 'Изменить оценку' : 'Добавить оценку')
const periods = computed(() => data.value.enrollments
  .filter(row => (!props.student || row.student === props.student.id) &&
    (props.quarter == null || row.quarter === props.quarter))
  .map(row => ({
    ...row,
    title: props.student
      ? [props.collections.classes.find(group => group.id === row.school_class)?.label,
         recordName('quarters', row.quarter, props.collections)].join(' · ')
      : resources.enrollments.label(row, props.collections),
  })))

const assigned = computed(() => enrollment.value
  ? assignmentsFor(enrollment.value, data.value['teaching-assignments']) : [])

const subjects = computed(() => {
  if (!enrollment.value) return []
  const marked = new Set(data.value.grades.filter(row => row.enrollment === enrollment.value.id)
    .map(row => row.teaching_assignment))
  return assigned.value.filter(row => !marked.has(row.id))
    .map(row => ({ title: recordName('subjects', row.subject, data.value), value: row.id }))
})

function selectPeriod(period) {
  enrollment.value = period
  assignment.value = null
  value.value = null
  error.value = ''
}

async function open() {
  original.value = null
  deleting.value = false
  data.value = null
  selectPeriod(null)
  busy.value = true
  dialog.value = true
  try {
    data.value = await loadCollections(['enrollments', 'teaching-assignments', 'subjects', 'grades'])
    if (periods.value.length === 1) selectPeriod(periods.value[0])
  } catch (e) {
    error.value = errorText(e)
  } finally {
    busy.value = false
  }
}

function edit(row, remove = false) {
  const context = props.student
    ? [personLabel(props.student), row.subject.name, resources.quarters.label(row.quarter)]
    : [recordName('enrollments', row.enrollment, props.collections),
       recordName('subjects', props.collections['teaching-assignments'].find(item => item.id === row.teaching_assignment)?.subject, props.collections)]
  original.value = { ...row, description: context.join(' · ') }
  deleting.value = remove
  error.value = ''
  value.value = row.value
  dialog.value = true
}
defineExpose({ open, edit })

async function save() {
  if (busy.value || !value.value || (!original.value && !assignment.value)) return
  busy.value = true
  error.value = ''
  try {
    if (original.value) {
      const path = `/api/grades/${original.value.id}/`
      if (deleting.value) await request(path, { method: 'DELETE' })
      else if (value.value !== original.value.value) await request(path, { method: 'PATCH', body: { value: value.value } })
    } else {
      const body = { enrollment: enrollment.value.id, teaching_assignment: assignment.value, value: value.value }
      await request('/api/grades/', { method: 'POST', body })
    }
    dialog.value = false
    emit('saved')
  } catch (e) {
    error.value = errorText(e, { enrollment: 'Зачисление', teaching_assignment: 'Предмет', value: 'Оценка' })
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <v-btn v-if="student" class="mt-4" color="primary" @click="open">Добавить оценку</v-btn>
  <v-dialog v-model="dialog" max-width="490" :persistent="busy" aria-labelledby="grade-title">
    <v-card rounded="sm">
      <form @submit.prevent="save">
        <v-card-title id="grade-title" class="pa-5">{{ title }}</v-card-title>
        <v-card-text class="px-5 pt-0">
          <template v-if="original">
            <p class="mb-4">{{ original.description }}</p>
            <p v-if="deleting">Оценка {{ original.value }} будет удалена. Отменить удаление нельзя.</p>
          </template>
          <template v-else>
            <h2 v-if="student" class="mb-4">{{ personLabel(student) }}</h2>
            <v-progress-linear v-if="busy && !data" indeterminate aria-label="Загрузка предметов" />
            <template v-if="data">
              <p v-if="!periods.length">
                {{ quarter ? 'У ученика нет зачисления за выбранную четверть.' : student ? 'У ученика нет зачислений.' : 'Нет зачислений.' }}
                Сначала добавьте запись в разделе «Зачисления».
              </p>
              <p v-else-if="periods.length === 1" class="mb-4">{{ periods[0].title }}</p>
              <v-autocomplete v-else :label="student ? 'Класс и четверть' : 'Зачисление ученика'"
                :items="periods" item-value="id" return-object no-data-text="Зачисления не найдены"
                :model-value="enrollment" :disabled="busy" @update:model-value="selectPeriod" />
              <v-select v-if="subjects.length" v-model="assignment" label="Предмет" :items="subjects" :disabled="busy" />
              <p v-else-if="assigned.length">За эту четверть все оценки уже выставлены. Их можно исправить в таблице.</p>
              <p v-else-if="enrollment">У класса нет предметов за эту четверть. Добавьте их в разделе «Назначения».</p>
            </template>
          </template>
          <v-select v-if="!deleting && (original || subjects.length)" v-model="value" label="Оценка" :items="marks" :disabled="busy" />
          <v-alert v-if="error" type="error" role="alert">{{ error }}</v-alert>
        </v-card-text>
        <v-card-actions class="px-5 pb-5">
          <v-btn :disabled="busy" @click="dialog = false">Отмена</v-btn>
          <v-btn v-if="original || subjects.length" type="submit" variant="flat" :color="deleting ? 'error' : 'primary'"
            :loading="busy" :disabled="!value || (!original && !assignment)">
            {{ deleting ? 'Подтвердить удаление' : 'Сохранить' }}
          </v-btn>
        </v-card-actions>
      </form>
    </v-card>
  </v-dialog>
</template>
