<script setup>
import { computed, inject, ref, watch } from 'vue'
import { fields, format, fullName } from './school'

const props = defineProps({ kind: String })
const emit = defineEmits(['students'])
const { db, state, name, api, edit } = inject('school')
const teacher = ref(null)
const error = ref('')
const rows = computed(() => db[props.kind].filter(row => {
  if (['classes', 'quarters'].includes(props.kind)) return row.academic_year === state.year
  if (['students', 'assignments'].includes(props.kind)) return row.school_class === state.schoolClass
  return true
}))
const remove = { teachers: 'Уволить', students: 'Выбытие' }

function display(row, [field, , type]) {
  const value = row[field]
  if (type === 'date') return format(value)
  if (db[type]) return name(type, value)
  if (typeof type === 'object') return type[value]
  return value || '—'
}

async function details(id) {
  error.value = ''
  teacher.value = null
  try {
    teacher.value = await api('teachers/' + id + '/subjects/')
  } catch (e) {
    error.value = e.message
  }
}
watch(rows, () => { teacher.value = null })
</script>

<template>
  <div class="actions">
    <v-btn color="primary" @click="edit(kind)">Добавить</v-btn>
  </div>
  <p v-if="error" role="alert">{{ error }}</p>
  <section v-if="teacher" class="panel">
    <button class="link float-right" @click="teacher = null">Закрыть</button>
    <h2>{{ fullName(teacher.teacher) }}</h2>
    <p v-if="!teacher.subjects.length">Нет учебной нагрузки</p>
    <template v-for="subject in teacher.subjects" :key="subject.id">
      <h3>{{ subject.name }}</h3>
      <p v-for="a in subject.classes" :key="a.id">{{ name('classes', a.school_class) }} · {{ format(a.start_date) }} – {{ format(a.end_date) }}</p>
    </template>
  </section>
  <div class="sheet">
    <table>
      <thead><tr><th v-for="[field, title] in fields[kind]" :key="field">{{ title }}</th><th>Действия</th></tr></thead>
      <tbody>
        <tr v-for="row in rows" :key="row.id">
          <td v-for="field in fields[kind]" :key="field[0]">{{ display(row, field) }}</td>
          <td>
            <button v-if="kind === 'teachers'" class="link" @click="details(row.id)">Предметы и классы</button>
            <button v-if="kind === 'classes'" class="link" @click="state.schoolClass = row.id; emit('students')">Ученики</button>
            <button class="link" @click="edit(kind, row)">Изменить</button>
            <button class="link danger" @click="edit(kind, row, true)">{{ remove[kind] || 'Удалить' }}</button>
          </td>
        </tr>
      </tbody>
    </table>
    <p v-if="!rows.length" class="empty">Нет записей</p>
  </div>
</template>
