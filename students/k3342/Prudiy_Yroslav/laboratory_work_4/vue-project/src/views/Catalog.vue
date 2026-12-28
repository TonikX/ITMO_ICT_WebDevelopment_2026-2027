<script setup>
import { ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, message, session } from '../api'
import { sections, labels, actions, formatData, fullName, date, endings } from '../catalog'

const route = useRoute(), router = useRouter()
const tab = ref(route.name)
const section = computed(()=>sections[tab.value])
const data = ref({}), loading = ref(false), error = ref(''), search = ref(''), filter = ref('')
const display = computed(()=>formatData(data.value))
const headers = computed(()=>[
  ...Object.entries(section.value.columns).map(([key,title])=>({key,title})),
  { key:'actions', title:'Действия', sortable:false, align:'end' }
])
const rows = computed(()=>(display.value.rows[tab.value] || []).filter(r=>!filter.value || r.status===filter.value))
const filters = { copies:['Доступен','На руках','Списан'], readers:['Активен','Более года','Выписан'], loans:['На руках',...Object.values(endings)] }
let request = 0
async function load() {
  const id = ++request
  loading.value = true
  error.value = ''
  try {
    const result = await Promise.all(section.value.load.map(async key=>[key,await api.get('/api/'+key+'/')]))
    if (id !== request) return
    data.value = Object.fromEntries(result)
    if (route.query.new) { open('add'); router.replace({path:route.path}) }
  } catch(e) { if(id===request) error.value = message(e) }
  finally { if(id===request) loading.value = false }
}
const dialog = ref(false), action = ref(''), current = ref(null), form = ref({})
const saving = ref(false), issue = ref(''), detail = ref(null), pending = ref(false)
const fields = computed(()=>{
  if (action.value==='add') return section.value.fields
  if (action.value==='edit') return section.value.fields.filter(k=>!['ticket_number','hall'].includes(k))
  return actions[action.value]?.[1] || []
})
const heading = computed(()=>action.value==='add'?section.value.add:actions[action.value]?.[0] || 'Карточка')
const caption = computed(()=>{
  const r=current.value
  return r && (r.title || r.full_name || r.name || [r.inventory_number||r.number,r.bookName,r.person,r.ticket_number].filter(Boolean).join(' · '))
})
const optional = ['middle_name','academic_degree']
function operations(row) {
  switch(tab.value) {
    case 'readers': return row.excluded_at?[]:['edit','reregister','transfer','exclude']
    case 'copies': return row.written_off_at?[]:['transfer','write-off']
    case 'loans': return row.closed_at?[]:['return','lost']
    default: return ['edit','remove']
  }
}
function choices(key) {
  const list=display.value.choices[key]
  return key==='hall' && action.value==='transfer'?list.filter(o=>o.value!==current.value.hall):list
}
let detailId=0
async function open(type, row=null) {
  const id=++detailId
  action.value=type
  current.value=row
  issue.value=''
  detail.value=null
  form.value=Object.fromEntries(fields.value.map(k=>[k,row?.[k] ?? (k==='authors'?[]:null)]))
  if(type==='transfer') form.value.hall=null
  dialog.value=true
  pending.value=type==='info'
  if(!pending.value) return
  const path='/api/'+tab.value+'/'+row.id+'/'
  try {
    const result=await api.get(path+(tab.value==='readers'?'loans/?history=1':tab.value==='copies'?'placements/':''))
    if(id===detailId) detail.value=result
  } catch(e) { if(id===detailId) issue.value=message(e) }
  finally { if(id===detailId) pending.value=false }
}
async function save() {
  if(saving.value) return
  issue.value=''
  const body={...form.value}
  for(const key of fields.value) {
    if(typeof body[key]==='string') body[key]=body[key].trim()
    if(body[key]==null || body[key]==='' || body[key]?.length===0) {
      if(optional.includes(key)) body[key]=null
      else { issue.value='Заполните поле «'+labels[key]+'»'; return }
    }
  }
  const path='/api/'+tab.value+'/'
  const item=path+current.value?.id+'/'
  saving.value=true
  try {
    if(action.value==='add') await api.post(path,body)
    else if(action.value==='edit') await api.patch(item,body)
    else if(action.value==='remove') await api.delete(item)
    else await api.post(item+action.value+'/',body)
    dialog.value=false
    session.notice='Изменения сохранены'
    filter.value=''
    search.value=''
    await load()
  } catch(e) { issue.value=message(e) }
  finally { saving.value=false }
}
watch(tab,()=>{ filter.value=''; search.value=''; data.value={}; load() },{immediate:true})
</script>
<template>
  <v-tabs v-if="route.name==='books'" v-model="tab" class="mb-5" color="primary">
    <v-tab value="books">Книги</v-tab><v-tab value="authors">Авторы</v-tab>
  </v-tabs>
  <v-card>
    <div class="toolbar">
      <v-text-field v-model="search" label="Поиск" clearable prepend-inner-icon="mdi-magnify"/>
      <v-select v-if="filters[tab]" v-model="filter" :items="filters[tab]" clearable label="Статус" hide-details density="comfortable" variant="outlined"/>
      <v-btn variant="text" icon="mdi-refresh" aria-label="Обновить" :disabled="loading" @click="load"/>
      <v-btn color="primary" prepend-icon="mdi-plus" :disabled="loading || !!error" @click="open('add')">{{ section.add }}</v-btn>
    </div>
    <v-alert v-if="error" type="error" variant="tonal">{{ error }} <v-btn @click="load">Повторить</v-btn></v-alert>
    <v-data-table v-else :items="rows" :headers="headers" :search="search || ''" :loading="loading"
      :items-per-page="10" no-data-text="Нет записей по заданным условиям" hover>
      <template #item.status="{item}">
        <v-chip size="small" :color="['На руках','Более года'].includes(item.status)?'#91520c':'primary'">{{ item.status }}</v-chip>
      </template>
      <template #item.actions="{item}">
        <div class="actions">
          <v-btn v-if="!['loans','authors'].includes(tab)" color="primary" variant="text" size="small" @click="open('info',item)">
            {{ tab==='readers'?'Книги':tab==='copies'?'История':'Подробнее' }}
          </v-btn>
          <v-menu v-if="operations(item).length">
            <template #activator="{props}">
              <v-btn v-bind="props" aria-label="Действия" icon="mdi-dots-horizontal" size="small" variant="text"/>
            </template>
            <v-list>
              <v-list-item v-for="op in operations(item)" :key="op" :title="actions[op][0]" @click="open(op,item)"/>
            </v-list>
          </v-menu>
        </div>
      </template>
    </v-data-table>
  </v-card>
  <v-dialog v-model="dialog" max-width="620" :persistent="saving" scrollable>
    <v-card>
      <v-card-title class="pt-5 px-6">{{ heading }}</v-card-title>
      <v-card-text>
        <p v-if="caption" class="mb-4">{{ caption }}</p>
        <v-alert v-if="issue" type="error" variant="tonal" class="mb-4">{{ issue }}</v-alert>
        <v-progress-linear v-if="pending" indeterminate/>
        <template v-if="detail">
          <template v-if="tab==='books'">
            <p>{{ detail.authors.map(a=>a.full_name).join(', ') }}</p>
            <p>{{ detail.publisher }}, {{ detail.publication_year }} · {{ detail.cipher }}</p>
            <h3>Фонд по залам</h3>
            <p v-for="h in detail.stock_by_hall" :key="h.hall">{{ display.hallName(h.hall) }} — {{ h.copies }}</p>
            <h3>Экземпляры</h3>
            <p v-for="c in detail.copies" :key="c.id">{{ c.inventory_number }} · {{ c.written_off_at?'Списан':display.hallName(c.hall) }}</p>
            <p v-if="!detail.copies.length">Экземпляров нет</p>
          </template>
          <template v-if="tab==='halls'">
            <p>Вместимость — {{ detail.capacity }} · Экземпляров — {{ current.stock }}</p>
            <h3>Закреплённые читатели</h3>
            <p v-for="r in detail.readers" :key="r.reader.id">{{ fullName(r.reader) }} · {{ r.reader.ticket_number }} · с {{ date(r.started_at) }}</p>
            <p v-if="!detail.readers.length">Нет читателей</p>
          </template>
          <template v-if="tab==='readers'">
            <h3>Книги на руках</h3>
            <p v-if="!detail.some(l=>!l.closed_at)">Открытых выдач нет</p>
            <p v-for="l in detail.filter(l=>!l.closed_at)" :key="l.id">{{ l.copy.book.title }} · {{ l.copy.inventory_number }} · с {{ date(l.issued_at) }}</p>
            <h3>Завершённые выдачи</h3>
            <p v-for="l in detail.filter(l=>l.closed_at)" :key="l.id">{{ l.copy.book.title }} · {{ endings[l.close_reason] }} · {{ date(l.closed_at) }}</p>
            <p v-if="!detail.some(l=>l.closed_at)">Нет записей</p>
          </template>
          <template v-if="tab==='copies'">
            <p v-for="h in detail" :key="h.id">{{ display.hallName(h.hall) }} · {{ date(h.started_at) }} — {{ h.ended_at?date(h.ended_at):'сейчас' }}</p>
          </template>
        </template>
        <form v-else-if="action!=='info'" id="editor" class="stack" @submit.prevent="save">
          <p v-if="actions[action]?.[2]">{{ actions[action][2] }}</p>
          <template v-for="key in fields" :key="key">
            <v-autocomplete v-if="choices(key)" v-model="form[key]" :label="labels[key]" :items="choices(key)"
              :multiple="key==='authors'" :chips="key==='authors'" no-data-text="Нет подходящих записей"/>
            <v-text-field v-else v-model="form[key]" :label="labels[key]+(optional.includes(key)?' (необязательно)':'')"
              :type="key==='birth_date'?'date':['capacity','publication_year'].includes(key)?'number':'text'" min="1" :required="!optional.includes(key)"/>
          </template>
        </form>
      </v-card-text>
      <v-card-actions class="pa-4">
        <v-btn :disabled="saving" @click="dialog=false">{{ action==='info'?'Закрыть':'Отмена' }}</v-btn>
        <v-btn v-if="action!=='info'" type="submit" form="editor" variant="flat" color="primary" :loading="saving">
          {{ ['remove','lost','exclude','write-off','return'].includes(action)?heading:'Сохранить' }}
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
