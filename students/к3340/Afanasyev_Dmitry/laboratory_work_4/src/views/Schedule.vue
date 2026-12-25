<script setup>
import { computed, ref } from 'vue'
import { api, db, termId } from '../api'
import { courses, term, name, options, range } from '../data'
import Records from '../components/Records.vue'
const editor = ref(),
  answer = ref('')
const days = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
const slots = computed(() => {
  const entries = {}
  for (const lesson of db.lessons) {
    const course = term.value.assignments.find(a => a.id === lesson.assignment)
    if (course) entries[lesson.weekday + '-' + lesson.period] = { ...lesson, course }
  }
  return entries
})
function slot(day, period) {
  return slots.value[day + '-' + period]
}
const fields = computed(() => ({
  assignment: {
    label: 'Предмет и учитель',
    options: courses.value.map((a) => [
      a.id,
      name('subjects', a.subject) + ' · ' + name('teachers', a.teacher),
    ]),
  },
  room: { label: 'Кабинет', options: options('rooms') },
  weekday: { label: 'День недели', options: days.map((d, i) => [i + 1, d]) },
  period: { label: 'Номер урока', options: range(12) },
}))
function addLesson() {
  answer.value = ''
  editor.value.edit()
}
async function select(day, period) {
  const lesson = slot(day, period)
  answer.value = ''
  editor.value.edit(lesson || { weekday: day, period })
  if (lesson) {
    try {
      const data = await api('/terms/' + termId.value + '/lesson/' + day + '/' + period + '/')
      answer.value = days[day - 1] + ', урок ' + period + ' · ' + data.subject + ', каб. ' + data.room
    } catch (e) {
      answer.value = e.message
    }
  }
}
</script>
<template>
  <section v-if="term" :key="termId" class="panel week">
    <div class="row">
      <h2>Учебная неделя</h2>
      <v-btn v-if="courses.length" @click="addLesson">Добавить урок</v-btn>
    </div>
    <p v-if="!courses.length">
      <RouterLink to="/classes">Назначьте учителя на предмет</RouterLink>, чтобы добавить урок.
    </p>
    <div class="scroll">
      <table>
        <thead>
          <tr>
            <th>№</th>
            <th v-for="day in days" :key="day">{{ day }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in 12" :key="p">
            <th>{{ p }}</th>
            <td v-for="(day, i) in days" :key="day">
              <button
                :aria-label="day + ', урок ' + p"
                :disabled="!courses.length && !slot(i + 1, p)"
                @click="select(i + 1, p)"
              >
                <template v-if="slot(i + 1, p)">
                  <b>{{ name('subjects', slot(i + 1, p).course.subject) }}</b>
                  <small
                    >{{ name('teachers', slot(i + 1, p).course.teacher) }} ·
                    {{ name('rooms', slot(i + 1, p).room) }}</small
                  > </template
                ><span v-else>+</span>
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <Records
      ref="editor"
      custom
      resource="lessons"
      :fields="fields"
      :title="answer || 'Урок'"
      @saved="answer = ''"
    />
  </section>
  <RouterLink v-else to="/classes">Создать класс</RouterLink>
</template>
