<script setup>
import { computed, inject, ref, watch } from 'vue'
import { day, format, statuses } from './school'

const { db, state, lookup, name, edit, api } = inject('school')
const weekdays = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
const date = ref(day())
const weekday = ref(1)
const number = ref(1)
const result = ref('')
const assignments = computed(() => db.assignments.filter(a => a.school_class === state.schoolClass))
const lessons = computed(() => db.lessons.filter(l => assignments.value.some(a => a.id === l.teaching_assignment)))
const monday = computed(() => day(date.value, -((new Date(date.value).getUTCDay() + 6) % 7)))
const dates = computed(() => weekdays.map((_, i) => day(monday.value, i)))
const week = computed(() => lessons.value.filter(l => dates.value.includes(l.date)))
const count = computed(() => Math.max(6, ...week.value.map(l => l.lesson_number)))
watch(() => state.schoolClass, () => {
  date.value = lessons.value.at(-1)?.date || assignments.value[0]?.start_date || day()
}, { immediate: true })
watch([date, weekday, number, week], () => { result.value = '' })

function openLesson(lesson = {}) {
  edit('lessons', { date: monday.value, lesson_number: 1, ...lesson })
}

async function find() {
  const params = new URLSearchParams({ class_id: state.schoolClass, week_of: monday.value,
    weekday: weekday.value, lesson_number: number.value })
  result.value = ''
  try {
    const { subject, lesson } = await api('analytics/subject-at-slot/?' + params)
    result.value = [subject.name, name('teachers', lesson.actual_teacher), 'каб. ' + name('classrooms', lesson.classroom)].join(' · ')
  } catch (e) {
    result.value = e.status === 404 ? 'На это время уроков нет.' : e.message
  }
}
</script>

<template>
  <p v-if="!assignments.length" class="empty">Сначала добавьте учебную нагрузку для класса.</p>
  <template v-else>
    <div class="tools">
      <button class="link" @click="date = day(monday, -7)">← Неделя</button>
      <label>Дата недели<input type="date" :value="date" @change="date = $event.target.value || date"></label>
      <button class="link" @click="date = day(monday, 7)">Неделя →</button>
      <v-btn color="primary" @click="openLesson()">Добавить урок</v-btn>
    </div>
    <div class="sheet">
      <table class="week">
        <thead><tr><th>№</th><th v-for="(d, i) in dates" :key="d">{{ weekdays[i] }} {{ format(d).slice(0, 5) }}</th></tr></thead>
        <tbody>
          <tr v-for="n in count" :key="n">
            <th>{{ n }}</th>
            <td v-for="d in dates" :key="d">
              <button v-for="l in week.filter(item => item.date === d && item.lesson_number === n)" :key="l.id"
                :class="['lesson', l.status]" @click="openLesson(l)">
                <strong>{{ name('subjects', lookup('assignments', l.teaching_assignment).subject) }}</strong>
                {{ name('teachers', l.actual_teacher) }} · каб. {{ name('classrooms', l.classroom) }}
                <span>{{ statuses[l.status] }}</span>
                <b v-if="l.actual_teacher !== lookup('assignments', l.teaching_assignment).teacher">Замена</b>
              </button>
              <button v-if="!week.some(l => l.date === d && l.lesson_number === n && l.status !== 'cancelled')"
                class="slot" :aria-label="'Добавить урок ' + n + ', ' + format(d)" @click="openLesson({ date: d, lesson_number: n })">+</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <form class="tools" @submit.prevent="find">
      <label>День<select v-model="weekday"><option v-for="(w,i) in weekdays" :key="w" :value="i+1">{{ w }}</option></select></label>
      <label>Урок<input v-model="number" type="number" min="1" required></label>
      <v-btn type="submit" variant="outlined">Найти предмет</v-btn>
      <output>{{ result }}</output>
    </form>
  </template>
</template>
