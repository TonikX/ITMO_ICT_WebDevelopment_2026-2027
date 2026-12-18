<script setup>
import {computed, onMounted, ref} from 'vue'
import {api} from './api'
import {labels, sections, actions} from './catalog'

const {section} = defineProps({section:String})
const [title,create,columns,fields] = sections[section]
const base = 'library/' + section + '/'
const db = ref({rooms:[],books:[],readers:[],loans:[]})
const query = ref('')
const error = ref('')
const busy = ref(false)
const modal = ref()
const operation = ref({})
const form = ref({})
const rows = computed(() => db.value[section].filter(row =>
  columns.split(' ').some(key => String(display(row,key)).toLowerCase().includes(query.value.toLowerCase()))
))
function display(row,key) {
  if (key === 'allocations') return row.allocations.map(a => a.reading_room_name+' × '+a.copies_count).join(', ') || '—'
  if (key === 'reading_room') return db.value.rooms.find(r=>r.id===row[key])?.name
  return row[key] ?? '—'
}
async function load() {
  const keys = section==='loans' ? Object.keys(db.value) : [...new Set([section,'rooms'])]
  await Promise.all(keys.map(async key => { db.value[key] = await api('library/'+key+'/') }))
}
async function run(fn) {
  busy.value = true
  error.value = ''
  try { await fn() } catch(e) { error.value = e.message }
  finally { busy.value = false }
}
onMounted(()=>run(load))

function open(row, action) {
  error.value = ''
  let path = base + (row ? row.id+'/' : '')
  let config = [row?'Изменить':create, fields, row?'PATCH':'POST']
  if (!row && section==='books') {
    path += 'accept/'
    config[1] += ' reading_room_id copies_count'
  }
  if (action) {
    path += action+'/'
    config = action==='expel-overdue' ? ['Исключить без перерегистрации за год',''] : actions[section][action]
  }
  const [name,keys,method='POST'] = config
  operation.value = {name,path,method,keys:keys.split(' ').filter(Boolean),row}
  form.value = Object.fromEntries(operation.value.keys.map(key=>[key,
    row?.[key] ?? ({copies_count:1,has_academic_degree:false,reading_room_id:row?.reading_room})[key] ?? ''
  ]))
  modal.value.showModal()
}
function available(book, room) {
  const stock = book?.allocations.find(a=>a.reading_room===room)?.copies_count || 0
  return stock - db.value.loans.filter(l=>!l.return_date && l.book===book?.id && l.reading_room===room).length
}
function options(key) {
  if (key==='education') return [['primary','Начальное'],['secondary','Среднее'],['higher','Высшее']]
  if (key==='book') return db.value.books.filter(b=>b.total_copies).map(b=>[b.id,b.cipher+' · '+b.title])
  if (key==='reader') return db.value.readers.filter(r=>!r.expulsion_date).map(r=>[r.id,r.ticket_number+' · '+r.full_name])
  const book = db.value.books.find(b=>b.id===form.value.book)
  return db.value.rooms.filter(r=>section!=='loans'||available(book,r.id)>0).map(r=>[r.id,r.number+' · '+r.name])
}
const assigned = ref([])
function showBooks(row) {
  operation.value = {name:'Книги на руках',row,readonly:true}
  assigned.value = []
  modal.value.showModal()
  run(async () => { assigned.value = await api(base+row.id+'/assigned-books/') })
}
function save() {
  if (operation.value.readonly) return
  if (busy.value) return
  run(async ()=>{
    await api(operation.value.path,operation.value.method,form.value)
    modal.value.close()
    await load()
  })
}
</script>
<template>
  <div class="d-flex align-items-center gap-3 flex-wrap mb-4">
    <h1 class="me-auto mb-0">{{title}} <small>{{rows.length}}</small></h1>
    <button v-if="section==='readers'" class="btn btn-outline-danger" @click="open(null,'expel-overdue')">Исключить просрочивших</button>
    <button class="btn btn-primary" :disabled="busy" @click="open()">＋ {{create}}</button>
  </div>
  <div class="panel">
    <input class="form-control mb-3" type="search" v-model.trim="query" placeholder="Поиск по таблице" aria-label="Поиск по таблице">
    <p v-if="error && !modal?.open" class="text-danger">{{error}}</p>
    <div class="table-responsive">
      <table class="table align-middle">
        <thead><tr><th v-for="key in columns.split(' ')" :key="key">{{labels[key]}}</th><th>Действия</th></tr></thead>
        <tbody><tr v-for="row in rows" :key="row.id">
          <td v-for="key in columns.split(' ')" :key="key">{{display(row,key)}}</td>
          <td>
            <button v-if="section==='readers'" class="btn btn-link btn-sm" @click="showBooks(row)">На руках</button>
            <button v-if="section!=='loans'"  class="btn btn-link btn-sm" @click="open(row)">Изменить</button>
            <template v-for="(config,key) in actions[section]" :key="key">
              <button v-if="!row.return_date && !(row.expulsion_date && key==='unsubscribe')" class="btn btn-link btn-sm" @click="open(row,key)">{{config[0]}}</button>
            </template>
            <span v-if="row.return_date">Закрыта</span>
          </td>
        </tr></tbody>
      </table>
    </div>
    <p v-if="!rows.length" class="text-center text-secondary py-4">{{busy?'Загрузка…':query?'Совпадений нет':'Записей пока нет'}}</p>
  </div>
  <dialog ref="modal" class="panel" @cancel="busy && $event.preventDefault()" @close="error=''">
    <form @submit.prevent="save">
      <h2>{{operation.name}}</h2>
      <p>{{operation.row?.title || operation.row?.full_name || operation.row?.book_title}}</p>
      <template v-if="operation.readonly">
        <p v-for="loan in assigned" :key="loan.id">{{loan.book_cipher}} · {{loan.book_title}} ({{loan.issue_date}})</p>
        <p v-if="!assigned.length && !busy && !error">Все книги возвращены</p>
      </template>
      <fieldset :disabled="busy">
        <label v-for="key in operation.keys" :key="key">{{labels[key]}}
          <select v-if="key.includes('reading_room') || ['education','book','reader'].includes(key)" v-model="form[key]" class="form-select" required @change="key==='book' && (form.reading_room='')">
            <option disabled value="">Выберите из списка</option>
            <option v-for="[id,name] in options(key)" :key="id" :value="id">{{name}}</option>
          </select>
          <input v-else-if="key==='has_academic_degree'" type="checkbox" class="form-check-input ms-2" v-model="form[key]">
          <input v-else-if="['number','capacity','publication_year','copies_count'].includes(key)" type="number" min="1" class="form-control" v-model.number="form[key]" required>
          <input v-else :type="key==='birth_date'?'date':'text'" class="form-control" v-model.trim="form[key]" required>
        </label>
        <p v-if="section==='loans'">Показаны только залы со свободным экземпляром выбранной книги.</p>
        <p v-if="error" class="text-danger" role="alert">{{error}}</p>
        <div class="d-flex gap-2 mt-3">
          <button v-if="!operation.readonly" class="btn btn-primary">{{operation.keys?.length?'Сохранить':'Подтвердить'}}</button>
          <button type="button" class="btn btn-light" @click="modal.close()">{{operation.readonly?'Закрыть':'Отмена'}}</button>
        </div>
      </fieldset>
    </form>
  </dialog>
</template>
