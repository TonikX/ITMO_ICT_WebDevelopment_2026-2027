<script setup>
import { computed, onMounted, provide, reactive, ref } from 'vue'
import { request } from './api'
import { titles, fields, format, fullName } from './school'
import Directory from './Directory.vue'
import Schedule from './Schedule.vue'
import Journal from './Journal.vue'
import Analytics from './Analytics.vue'
import Editor from './Editor.vue'

const props = defineProps({ token: String })
const emit = defineEmits(['expired'])
const page = ref('lessons')
const analyticsTab = ref('teacher-counts')
const state = reactive({ year: null, schoolClass: null, quarter: null, subject: null })
const db = reactive({})
const error = ref('')
const ready = ref(false)
const editor = ref()
const classes = computed(() => db.classes.filter(c => c.academic_year === state.year))
const quarters = computed(() => db.quarters.filter(q => q.academic_year === state.year))
const current = (items, id) => items.find(i => i.id === id)?.id ?? items[0]?.id ?? null

function selectYear() {
  state.year = current(db['academic-years'], state.year)
  state.schoolClass = current(classes.value, state.schoolClass)
  state.quarter = current(quarters.value, state.quarter)
  state.subject = current(db.subjects, state.subject)
}

async function api(path, options) {
  try {
    return await request('/api/' + path, { ...options, token: props.token })
  } catch (e) {
    if (e.status === 401) emit('expired')
    throw e
  }
}

async function load() {
  error.value = ''
  try {
    db['academic-years'] = await api('academic-years/')
    await Promise.all([...Object.keys(fields), 'grades'].filter(k => k !== 'academic-years').map(async key => {
      db[key] = await api(key + '/')
    }))
    state.year = db['academic-years'].at(-1)?.id
    selectYear()
    ready.value = true
  } catch (e) {
    error.value = e.status === 403 ? 'Для работы со школьными данными попросите администратора выдать право school.manage_school.' : e.message
  }
}

function lookup(key, id) {
  return db[key].find(item => item.id === id)
}

function name(key, id) {
  if (!id) return '—'
  const item = lookup(key, id)
  if (!item) return key === 'teachers' ? 'Уволен №' + id : '№' + id
  if (key === 'teachers' || key === 'students') return fullName(item)
  if (key === 'classes') return item.name + ' · ' + name('academic-years', item.academic_year)
  if (key === 'assignments') return [name('subjects', item.subject), name('teachers', item.teacher),
    format(item.start_date) + ' – ' + format(item.end_date)].join(' · ')
  return item.name ?? item.number
}

async function change(key, id, body) {
  const method = !body ? 'DELETE' : id ? 'PATCH' : 'POST'
  const result = await api(key + '/' + (id ? id + '/' : ''), { method, body })
  db[key] = await api(key + '/')
  if (key === 'classrooms' && !body) db.teachers = await api('teachers/')
  if (result && key === 'academic-years') state.year = result.id
  if (result && key === 'classes') {
    state.year = result.academic_year
    state.schoolClass = result.id
  }
  selectYear()
}

provide('school', { db, state, api, lookup, name, change, edit: (...args) => editor.value.open(...args) })
onMounted(load)
</script>

<template>
  <div v-if="error" role="alert">{{ error }} <v-btn @click="load">Повторить</v-btn></div>
  <p v-else-if="!ready">Загрузка…</p>
  <div v-else class="school">
    <nav aria-label="Разделы школы">
      <template v-for="(title, key) in titles" :key="key">
        <small v-if="key === 'lessons'">Учебный процесс</small>
        <small v-if="key === 'classes'">Школа</small>
        <small v-if="key === 'subjects'">Справочники</small>
        <button :aria-current="page === key ? 'page' : null" @click="page = key">{{ title }}</button>
      </template>
    </nav>
    <section class="content">
      <h1>{{ titles[page] }}</h1>
      <div v-if="!['teachers','subjects','classrooms','academic-years','analytics'].includes(page) || (page === 'analytics' && analyticsTab === 'similar-teachers')" class="tools">
        <label>Учебный год<select v-model="state.year" @change="selectYear">
          <option v-for="y in db['academic-years']" :key="y.id" :value="y.id">{{ y.name }}</option>
        </select></label>
        <label v-if="!['classes','quarters'].includes(page)">Класс<select v-model="state.schoolClass">
          <option v-for="c in classes" :key="c.id" :value="c.id">{{ c.name }}</option>
        </select></label>
        <label v-if="['grades','report'].includes(page)">Четверть<select v-model="state.quarter">
          <option v-for="q in quarters" :key="q.id" :value="q.id">{{ q.number }} четверть</option>
        </select></label>
        <label v-if="page === 'grades'">Предмет<select v-model="state.subject">
          <option v-for="s in db.subjects" :key="s.id" :value="s.id">{{ s.name }}</option>
        </select></label>
      </div>
      <schedule v-if="page === 'lessons'" />
      <journal v-else-if="['grades','report'].includes(page)" :key="page" :report="page === 'report'" />
      <analytics v-else-if="page === 'analytics'" v-model="analyticsTab" />
      <directory v-else :key="page" :kind="page" @students="page = 'students'" />
    </section>
    <editor ref="editor" />
  </div>
</template>
