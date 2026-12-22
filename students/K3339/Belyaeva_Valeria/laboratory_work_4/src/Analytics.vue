<script setup>
import { computed, inject, ref, watch } from 'vue'
import { day, fullName, categories } from './school'

const { api, state, name } = inject('school')
const tabs = { 'teacher-counts': 'Учителя по предметам', 'similar-teachers': 'Общие предметы',
  'class-composition': 'Состав классов', 'classroom-counts': 'Кабинеты' }
const tab = defineModel()
const date = ref(day())
const rows = ref([])
const error = ref('')
const dated = computed(() => ['teacher-counts', 'similar-teachers'].includes(tab.value))
const headings = computed(() => ({
  'teacher-counts': ['Предмет', 'Учителей'], 'similar-teachers': ['Учитель', 'Квалификация'],
  'class-composition': ['Класс', 'Мальчиков', 'Девочек'], 'classroom-counts': ['Категория', 'Кабинетов'],
})[tab.value])

watch([tab, date, () => state.schoolClass], async ([key], _, onCleanup) => {
  let active = true
  onCleanup(() => { active = false })
  rows.value = []
  error.value = ''
  if (dated.value && !date.value) return
  const params = new URLSearchParams()
  if (dated.value) params.set('date', date.value)
  if (key === 'similar-teachers') {
    if (!state.schoolClass) return
    params.set('class_id', state.schoolClass)
  }
  try {
    const result = await api('analytics/' + key + '/?' + params)
    if (!active) return
    if (key === 'teacher-counts') rows.value = result.map(r => [r.name, r.teacher_count])
    if (key === 'similar-teachers') rows.value = result.map(r => [fullName(r), r.qualification])
    if (key === 'class-composition') rows.value = result.map(r => [name('classes', r.id), r.boys, r.girls])
    if (key === 'classroom-counts') rows.value = Object.entries(result).map(([k, v]) => [categories[k], v])
  } catch (e) {
    if (active) error.value = e.message
  }
}, { immediate: true })
</script>

<template>
  <div class="tabs">
    <button v-for="(title,key) in tabs" :key="key" :aria-pressed="tab === key" @click="tab = key">{{ title }}</button>
  </div>
  <div v-if="dated" class="tools">
    <label>На дату<input v-model="date" type="date"></label>
    <p v-if="tab === 'similar-teachers'">Кто ещё ведёт предметы учителя информатики выбранного класса</p>
  </div>
  <p v-if="error" role="alert">{{ error }}</p>
  <div v-else class="sheet">
    <table>
      <thead><tr><th v-for="title in headings" :key="title">{{ title }}</th></tr></thead>
      <tbody><tr v-for="(row,i) in rows" :key="i"><td v-for="(v,j) in row" :key="j">{{ v }}</td></tr></tbody>
    </table>
    <p v-if="!rows.length" class="empty">Нет данных для выбранных условий</p>
  </div>
</template>
