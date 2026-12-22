<script setup>
import { computed, inject, ref } from 'vue'
import { fields, titles } from './school'

const { db, state, lookup, name, change } = inject('school')
const dialog = ref()
const key = ref('')
const draft = ref({})
const deleting = ref(false)
const busy = ref(false)
const error = ref('')
const removeLabel = computed(() => ({ teachers: 'Отметить увольнение', students: 'Отметить выбытие' })[key.value] || 'Удалить')

function open(kind, row = {}, remove = false) {
  key.value = kind
  deleting.value = remove
  error.value = ''
  draft.value = { academic_year: state.year, school_class: state.schoolClass,
    assigned_classroom: null, status: 'planned', ...row }
  dialog.value.showModal()
}
defineExpose({ open })

function options(type) {
  if (type !== 'assignments') return db[type]
  return db.assignments.filter(a => a.school_class === state.schoolClass)
}

function assignTeacher() {
  draft.value.actual_teacher = lookup('assignments', draft.value.teaching_assignment)?.teacher
}

async function save() {
  busy.value = true
  error.value = ''
  try {
    const body = Object.fromEntries(fields[key.value].map(([field]) => [field, draft.value[field]]))
    await change(key.value, draft.value.id, deleting.value ? undefined : body)
    dialog.value.close()
  } catch (e) {
    if (key.value === 'lessons' && e.message.includes('date, lesson_number, actual_teacher')) {
      error.value = 'В это время учитель уже ведёт другой урок.'
    } else if (key.value === 'lessons' && e.message.includes('date, lesson_number, classroom')) {
      error.value = 'В это время кабинет уже занят.'
    } else {
      error.value = e.message
    }
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <dialog ref="dialog" @close="key = ''" aria-labelledby="editor-title" @cancel="busy && $event.preventDefault()">
    <form v-if="key" @submit.prevent="save">
      <h2 id="editor-title">{{ titles[key] }} · {{ deleting ? removeLabel : draft.id ? 'Изменить' : 'Добавить' }}</h2>
      <p v-if="deleting">{{ removeLabel }} — {{ name(key, draft.id) }}?</p>
      <div v-else class="fields">
        <label v-for="[field, title, type, max] in fields[key]" :key="field">
          {{ title }}
          <select v-if="db[type] || typeof type === 'object'" v-model="draft[field]"
            :required="field !== 'assigned_classroom'" @change="field === 'teaching_assignment' && assignTeacher()">
            <option v-if="field === 'assigned_classroom'" :value="null">Не закреплён</option>
            <template v-if="db[type]">
              <option v-for="item in options(type)" :key="item.id" :value="item.id">{{ name(type, item.id) }}</option>
            </template>
            <template v-else>
              <option v-for="(label, value) in type" :key="value" :value="value">{{ label }}</option>
            </template>
          </select>
          <input v-else v-model="draft[field]" :type="type || 'text'" :required="field !== 'patronymic'"
            :min="type === 'number' ? 1 : undefined" :max="max">
        </label>
      </div>
      <p v-if="key === 'lessons' && !deleting && draft.teaching_assignment" class="muted">
        По нагрузке — {{ name('teachers', lookup('assignments', draft.teaching_assignment).teacher) }}.
        Замена действует только на этот урок.
      </p>
      <p v-if="error" role="alert">{{ error }}</p>
      <div class="actions">
        <v-btn variant="text" :disabled="busy" @click="dialog.close()">Назад</v-btn>
        <v-btn type="submit" :color="deleting ? '#95392e' : 'primary'" :loading="busy">{{ deleting ? removeLabel : 'Сохранить' }}</v-btn>
      </div>
    </form>
  </dialog>
</template>
