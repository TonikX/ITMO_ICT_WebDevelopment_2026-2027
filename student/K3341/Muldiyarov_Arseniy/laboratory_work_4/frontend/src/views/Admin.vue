<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { api, list, errorText } from '../api'
const tables = [
  { key:'games', title:'Игры', fields:[{key:'title',label:'Название'}, {key:'studio',label:'Студия',source:'studios'}, {key:'description',label:'Описание',type:'textarea'}] },
  { key:'studios',title:'Студии',fields:[{key:'name',label:'Название'},{key:'country',label:'Страна'}] },
  { key:'genres',title:'Жанры',fields:[{key:'name',label:'Название'}] },
  { key:'platforms',title:'Платформы',fields:[{key:'name',label:'Название'}] },
  { key:'game-genres',title:'Игры и жанры',fields:[{key:'game',label:'Игра',source:'games'},{key:'genre',label:'Жанр',source:'genres'}] },
  { key:'game-platforms',title:'Выпуски игр',fields:[{key:'game',label:'Игра',source:'games'},{key:'platform',label:'Платформа',source:'platforms'},{key:'release_date',label:'Дата выхода',type:'date', optional:true}] },
]
const selected = ref('games'), data = reactive({})
const table = computed(()=>tables.find(t=>t.key===selected.value))
const loading = ref(true), saving = ref(false), error = ref(''), note = ref('')
const dialog = ref(false), pendingDelete = ref(null), form = ref({}), editId = ref(null), formError = ref('')
const rows = computed(()=>data[selected.value] || [])
function options(field) { return (data[field.source] || []).map(x=>({title:x.title || x.name,value:x.id})) }
function display(row, field) {
  if(field.source) return options(field).find(x=>x.value===row[field.key])?.title || row[field.key]
  return row[field.key] || '—'
}
async function load() {
  loading.value=true; error.value=''
  try { const result=await Promise.all(tables.map(t=>list(t.key))); tables.forEach((t,i)=>data[t.key]=result[i]) }
  catch(e) { error.value=errorText(e) } finally { loading.value=false }
}
function open(row=null) {
  editId.value=row?.id ?? null
  form.value=Object.fromEntries(table.value.fields.map(f=>[f.key,row?.[f.key] ?? (f.source?null:'')]))
  formError.value=''; dialog.value=true
}
async function save() {
  saving.value=true; formError.value=''
  const payload=Object.fromEntries(table.value.fields.map(f=>[f.key, f.optional && !form.value[f.key]?null:form.value[f.key]]))
  try {
    const path=`/api/${selected.value}/`
    if(editId.value===null) await api.post(path,payload)
    else await api.patch(path+editId.value+'/',payload)
    dialog.value=false; note.value='Изменения сохранены.'; await load()
  } catch(e) { formError.value=errorText(e) } finally {saving.value=false}
}
async function remove() {
  if(!pendingDelete.value) return
  saving.value=true; error.value=''
  try { await api.delete(`/api/${selected.value}/${pendingDelete.value.id}/`); note.value='Запись удалена.'; await load() }
  catch(e) {error.value=errorText(e)} finally {saving.value=false;pendingDelete.value=null}
}
onMounted(load)
</script>
<template>
  <div class="page-heading"><div><h1>Управление каталогом</h1><p class="subtitle">Редактирование справочников, игр и связей между ними.</p></div></div>
  <v-alert v-if="error" type="error" class="mb-4">{{error}}</v-alert>
  <v-alert v-if="note" type="success" closable class="mb-4" @click:close="note=''">{{note}}</v-alert>
  <div class="panel">
    <v-tabs v-model="selected" color="primary" class="mb-5" show-arrows>
      <v-tab v-for="t in tables" :key="t.key" :value="t.key">{{t.title}}</v-tab>
    </v-tabs>
    <div class="d-flex flex-wrap justify-space-between align-center mb-4 ga-3"><h2 class="section-title mb-0">{{table.title}} ({{rows.length}})</h2>
      <v-btn color="primary" :disabled="loading" @click="open()">Добавить</v-btn></div>
    <v-progress-linear v-if="loading" color="primary" indeterminate />
    <v-table v-else-if="rows.length">
      <thead><tr><th>ID</th><th v-for="field in table.fields" :key="field.key">{{field.label}}</th><th>Действия</th></tr></thead>
      <tbody><tr v-for="row in rows" :key="row.id"><td>{{row.id}}</td><td v-for="field in table.fields" :key="field.key">{{display(row,field)}}</td>
        <td><v-btn size="small" variant="text" color="secondary" @click="open(row)">Изменить</v-btn><v-btn size="small" variant="text" color="error" @click="pendingDelete=row">Удалить</v-btn></td></tr></tbody>
    </v-table>
    <p v-else>Записей пока нет.</p>
  </div>
  <v-dialog v-model="dialog" :persistent="saving" max-width="540"><v-card class="pa-5">
    <h2 class="section-title">{{editId===null?'Новая запись':'Изменение записи'}} · {{table.title}}</h2>
    <form @submit.prevent="save">
      <template v-for="field in table.fields" :key="field.key">
        <v-select v-if="field.source" v-model="form[field.key]" :items="options(field)" :label="field.label" required />
        <v-textarea v-else-if="field.type==='textarea'" v-model="form[field.key]" :label="field.label" required />
        <v-text-field v-else v-model="form[field.key]" :label="field.label" :type="field.type || 'text'" :required="!field.optional" />
      </template>
      <v-alert v-if="formError" type="error" class="mb-4">{{formError}}</v-alert>
      <div class="d-flex justify-end ga-2"><v-btn variant="text" :disabled="saving" @click="dialog=false">Отмена</v-btn><v-btn type="submit" color="primary" :loading="saving">Сохранить</v-btn></div>
    </form>
  </v-card></v-dialog>
  <v-dialog :model-value="!!pendingDelete" max-width="420" :persistent="saving" @update:model-value="v=>{if(!v&&!saving)pendingDelete=null}">
    <v-card class="pa-5"><h2 class="section-title">Удалить запись?</h2><p class="mb-4">Объект будет удалён, если на него не ссылаются другие записи.</p>
      <div class="d-flex justify-end ga-2"><v-btn variant="text" :disabled="saving" @click="pendingDelete=null">Отмена</v-btn><v-btn color="error" :loading="saving" @click="remove">Удалить</v-btn></div></v-card></v-dialog>
</template>
