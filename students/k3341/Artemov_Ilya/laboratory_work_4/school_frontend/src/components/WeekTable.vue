<script setup>
import { computed } from 'vue'
import { recordName, weekdays } from '../resources'

const props = defineProps({ rows: Array, collections: Object })
const numbers = computed(() => [...new Set(props.rows.map(row => row.lesson_number))].sort((a, b) => a - b))
const days = computed(() => weekdays.slice(0, Math.max(5, ...props.rows.map(row => row.weekday))))
const slots = computed(() => new Map(props.rows.map(row => [`${row.weekday}-${row.lesson_number}`, row])))
const grid = computed(() => numbers.value.map(number => ({
  number, cells: days.value.map(day => slots.value.get(`${day.value}-${number}`)),
})))
</script>

<template>
  <v-table class="record-table week-table" aria-label="Расписание класса на неделю">
    <thead><tr><th scope="col">Урок</th><th v-for="day in days" :key="day.value" scope="col">{{ day.title }}</th></tr></thead>
    <tbody>
      <tr v-for="line in grid" :key="line.number">
        <th scope="row">{{ line.number }}</th>
        <td v-for="(lesson, index) in line.cells" :key="index">
          <template v-if="lesson">
            <strong>{{ recordName('subjects', lesson.subject, collections) }}</strong>
            <div>Каб. {{ recordName('classrooms', lesson.classroom, collections) }}</div>
            <strong v-if="lesson.actual_teacher" class="text-primary">Замена</strong>
            <div>{{ recordName('teachers', lesson.teacher, collections) }}</div>
          </template>
          <span v-else>—</span>
        </td>
      </tr>
    </tbody>
  </v-table>
</template>
