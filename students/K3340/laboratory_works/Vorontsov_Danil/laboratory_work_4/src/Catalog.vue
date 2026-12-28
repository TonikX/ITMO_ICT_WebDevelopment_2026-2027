<script setup>
import { ref, computed, reactive } from 'vue'
import { api, list, run, user, busy, error } from './api'
import Group from './Group.vue'

const { kind } = defineProps({ kind: String })
const titles = { clubs:'Клубы', climbers:'Альпинисты', mountains:'Вершины', ascents:'Восхождения' }
const fields = {
  clubs: { name:'Название', city:'Город', country:'Страна', contact_name:'Контактное лицо', phone:'Телефон', email:'Почта' },
  climbers: { full_name:'ФИО', club:'Клуб', address:'Адрес' },
  mountains: { name:'Название', height_m:'Высота, м', country:'Страна', region:'Район' },
  ascents: { mountain:'Вершина', organizer_club:'Организатор', route_description:'Маршрут',
    planned_start_at:'Начало по плану', planned_end_at:'Конец по плану',
    actual_start_at:'Фактическое начало', actual_end_at:'Фактическое окончание',
    group_success:'Итог группы', group_notes:'Примечание' }
}[kind]
const data = reactive({})
const search = ref('')
const draft = ref(null)
const detail = ref(null)
const base = 'api/' + kind + '/'
const links = { club:'clubs', organizer_club:'clubs', mountain:'mountains' }
const optional = ['actual_start_at','actual_end_at','group_success','group_notes']
const columns = kind === 'ascents' ? Object.keys(fields).slice(0,4) : Object.keys(fields)

async function load() {
  const sources = kind === 'ascents' ? ['clubs','mountains'] : kind === 'climbers' ? ['clubs'] : []
  await Promise.all([...sources, kind].map(async key => data[key] = await list(key)))
}
run(load)

function display(row, key) {
  const value = row[key]
  if (links[key]) return data[links[key]]?.find(item => item.id === value)?.name
  if (key.endsWith('_at')) return value ? value.slice(0,16).replace('T',' ') : '—'
  if (key === 'group_success') return value == null ? '—' : value ? 'Успех' : 'Без успеха'
  return value || '—'
}
function status(row) {
  if (row.actual_end_at) return display(row, 'group_success')
  return row.actual_start_at ? 'В пути' : 'Запланировано'
}
const rows = computed(() => (data[kind] || []).filter(row =>
  columns.some(key => String(display(row,key)).toLowerCase().includes(search.value.toLowerCase()))))

function edit(row = {}) {
  error.value = ''
  detail.value = null
  draft.value = { id: row.id }
  for (const key in fields) {
    const value = row[key]
    draft.value[key] = key.endsWith('_at') ? value?.slice(0,19) : value
  }
}
function open(id) {
  run(async () => detail.value = await api(base + id + '/'))
}
function save() {
  run(async () => {
    const { id, ...body } = draft.value
    for (const key in body) {
      if (key.endsWith('_at')) body[key] = body[key] ? body[key] + '+03:00' : null
    }
    const result = await api(base + (id ? id + '/' : ''), id ? 'PATCH' : 'POST', body)
    draft.value = null
    search.value = ''
    await load()
    if (kind === 'ascents') detail.value = await api(base + result.id + '/')
  })
}
function remove(row) {
  if (!confirm('Удалить запись «' + display(row,columns[0]) + '»?')) return
  run(async () => {
    await api(base + row.id + '/', 'DELETE')
    detail.value = null
    await load()
  })
}
</script>

<template>
  <div class="row">
    <h1>{{ titles[kind] }}</h1>
    <span class="spacer"></span>
    <template v-if="!draft && !detail">
      <input type="search" placeholder="Поиск" v-model.trim="search">
      <v-btn v-if="user.is_staff" @click="edit()">Добавить</v-btn>
    </template>
    <v-btn v-else variant="outlined" @click="detail=null; draft=null; error=''">К списку</v-btn>
  </div>
  <v-card v-if="draft">
    <h2>{{ draft.id ? 'Изменение записи' : 'Новая запись' }}</h2>
    <p v-if="kind==='ascents'">Время московское. Сохраните старт перед вводом результатов участников.</p>
    <form @submit.prevent="save">
      <div class="grid">
        <label v-for="(label,key) in fields" :key="key">{{ label }}
          <select v-if="links[key]" v-model="draft[key]" required>
            <option v-for="item in data[links[key]]" :key="item.id" :value="item.id">{{ item.name }} · {{ item.city || item.region }}</option>
          </select>
          <select v-else-if="key==='group_success'" v-model="draft[key]">
            <option :value="null">Без итога</option><option :value="true">Успех</option><option :value="false">Без успеха</option>
          </select>
          <input v-else v-model="draft[key]" :required="!optional.includes(key)"
            :type="key.endsWith('_at') ? 'datetime-local' : key==='height_m' ? 'number' : key==='email' ? 'email' : 'text'"
            :step="key.endsWith('_at') ? 1 : undefined">
        </label>
      </div>
      <v-btn type="submit" :disabled="busy">Сохранить</v-btn>
    </form>
  </v-card>
  <v-card v-else-if="detail">
    <div class="grid">
      <div v-for="(label,key) in fields" :key="key"><small>{{ label }}</small><br>{{ display(detail,key) }}</div>
    </div>
    <v-btn v-if="user.is_staff" @click="edit(detail)">Изменить</v-btn>
    <Group v-if="kind==='ascents'" :ascent="detail" @refresh="open(detail.id)" />
    <template v-else>
      <h2>Восхождения на вершину</h2>
      <p v-if="!detail.ascents.length">Восхождений пока нет.</p>
      <p v-for="a in detail.ascents" :key="a.id">{{ display(a,'planned_start_at') }} · {{ a.route_description }} · {{ status(a) }}</p>
    </template>
  </v-card>
  <v-table v-else>
    <thead><tr><th v-for="key in columns" :key="key">{{ fields[key] }}</th>
      <th v-if="kind==='ascents'">Статус</th><th></th></tr></thead>
    <tbody>
      <tr v-for="row in rows" :key="row.id">
        <td v-for="key in columns" :key="key">{{ display(row,key) }}</td>
        <td v-if="kind==='ascents'"><span class="tag">{{ status(row) }}</span></td>
        <td>
          <button v-if="['ascents','mountains'].includes(kind)" @click="open(row.id)">Открыть</button>
          <button v-else-if="user.is_staff" @click="edit(row)">Изменить</button>
          <button v-if="user.is_staff" class="danger" @click="remove(row)">Удалить</button>
        </td>
      </tr>
      <tr v-if="!rows.length && !busy"><td colspan="8">Записей нет</td></tr>
    </tbody>
  </v-table>
</template>
