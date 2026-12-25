<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { db, termId } from '../api'
import { term, options, range, roster } from '../data'
import Records from '../components/Records.vue'
const current = useRoute().name
const fields = computed(() => ({
  teachers: {
    name: { label: 'Имя и фамилия' },
    room: { label: 'Кабинет', options: options('rooms'), optional: true },
  },
  subjects: { name: { label: 'Предмет' } },
  rooms: {
    number: { label: 'Номер' },
    kind: {
      label: 'Тип кабинета',
      options: [
        ['basic', 'Базовый'],
        ['profile', 'Профильный'],
      ],
    },
  },
  students: {
    last_name: { label: 'Фамилия' },
    first_name: { label: 'Имя' },
    sex: {
      label: 'Пол',
      options: [
        ['M', 'Мальчик'],
        ['F', 'Девочка'],
      ],
    },
  },
  terms: {
    code: { label: 'Класс' },
    year: { label: 'Учебный год (начало)', type: 'number' },
    quarter: { label: 'Четверть', options: range(4) },
    head: { label: 'Классный руководитель', options: options('teachers'), optional: true },
  },
  assignments: {
    subject: { label: 'Предмет', options: options('subjects') },
    teacher: { label: 'Учитель', options: options('teachers') },
  },
  enrollments: { student: { label: 'Ученик', options: options('students') } },
}))
const titles = {
  teachers: 'Преподаватели',
  rooms: 'Учебные кабинеты',
  subjects: 'Учебные предметы',
  students: 'Список учеников',
}
</script>
<template>
  <template v-if="current === 'classes'">
    <Records title="Классы по четвертям" resource="terms" :fields="fields.terms" :rows="db.terms" />
    <div v-if="term" :key="termId" class="split">
      <Records
        :title="'Состав ' + term.code"
        resource="enrollments"
        :fields="fields.enrollments"
        :rows="roster"
        :defaults="{ term: termId }"
      />
      <Records
        :title="'Назначения · ' + term.code"
        resource="assignments"
        :fields="fields.assignments"
        :rows="term.assignments"
        :defaults="{ term: termId }"
      />
    </div>
  </template>
  <Records
    v-else
    :title="titles[current]"
    :resource="current"
    :fields="fields[current]"
    :rows="db[current]"
  />
</template>
