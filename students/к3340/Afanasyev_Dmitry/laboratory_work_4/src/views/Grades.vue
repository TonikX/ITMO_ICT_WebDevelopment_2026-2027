<script setup>
import { computed, ref } from 'vue'
import { db } from '../api'
import { courses, name, roster, term } from '../data'
import Records from '../components/Records.vue'
const editor = ref()
const title = ref('')
const subjects = computed(() => [...new Set(courses.value.map((a) => a.subject))])
const fields = { mark: { label: 'Оценка', options: [2, 3, 4, 5].map((n) => [n, n]) } }
const defaults = ref({})
function grade(enrollment, id) {
  return db.grades.find(
    (g) =>
      g.enrollment === enrollment &&
      term.value.assignments.some((a) => a.id === g.assignment && a.subject === id),
  )
}
function edit(e, id) {
  const g = grade(e.id, id)
  defaults.value = {
    enrollment: e.id,
    assignment: g?.assignment || courses.value.find((a) => a.subject === id).id,
  }
  title.value = name('students', e.student) + ' · ' + name('subjects', id)
  editor.value.edit(g || {})
}
</script>
<template>
  <section class="panel">
    <div class="row">
      <h2>Четвертные оценки</h2>
      <RouterLink to="/analytics">Ведомость</RouterLink>
    </div>
    <div v-if="roster.length && subjects.length" class="scroll">
      <table>
        <thead>
          <tr>
            <th>Ученик</th>
            <th v-for="id in subjects" :key="id">{{ name('subjects', id) }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="e in roster" :key="e.id">
            <td>{{ name('students', e.student) }}</td>
            <td v-for="id in subjects" :key="id">
              <button
                class="mark"
                :aria-label="name('students', e.student) + ' ' + name('subjects', id)"
                @click="edit(e, id)"
              >
                {{ grade(e.id, id)?.mark || '+' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else><RouterLink to="/classes">Добавьте учеников и назначения в классе</RouterLink></p>
    <Records
      ref="editor"
      custom
      resource="grades"
      :title="title"
      :fields="fields"
      :defaults="defaults"
    />
  </section>
</template>
