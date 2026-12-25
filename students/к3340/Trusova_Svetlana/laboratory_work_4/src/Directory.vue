<script setup>
import {computed,ref,watch} from 'vue'
import {useRoute,useRouter} from 'vue-router'
import {db,dean,dispatcher,current,api,run,reload,busy} from './store'
import {fields,titles,options,cell,names} from './catalog'
const {kind}=defineProps({kind:String})
const router=useRouter(), route=useRoute()
const lessons=kind==='lessons'
const editAllowed=computed(()=>lessons?dispatcher.value:dean.value)
const columns=computed(()=>{
  if(lessons) return ['weekday','lesson_no','group','subject','teacher','room']
  if(kind==='teachers') return [...fields[kind],'subjects']
  if(kind==='groups'&&dean.value) return [...fields[kind],'students']
  return fields[kind]
})
const search=ref(''),filter=ref({semester:current.value,group:Number(route.query.group)||null,teacher:Number(route.query.teacher)||null})
const filters=lessons?['semester','group','weekday','teacher']:kind==='students'?['group']:kind==='assignments'?['teacher','subject']:[]
const rows=computed(()=>db[kind].filter(row=>
  filters.every(k=>!filter.value[k]||row[k]===filter.value[k]) &&
  columns.value.map(k=>cell(row,k)).join(' ').toLowerCase().includes((search.value||'').trim().toLowerCase())))
const selected=ref({}), form=ref({}), modal=ref(false), deleting=ref(false)
watch(()=>db[kind],()=>{
  for(const k of filters) if(filter.value[k]&&!options(k).some(x=>x.value===filter.value[k])) filter.value[k]=null
})
function open(row={},remove=false){
  const defaults={semester:current.value,weekday:1,course:1,lesson_no:1}
  selected.value=row
  form.value={id:row.id}
  for(const key of fields[kind]) form.value[key]=row.id?row[key]:filter.value[key]??defaults[key]??null
  deleting.value=remove
  modal.value=true
}
const summary=computed(()=>columns.value.map(k=>cell(selected.value,k)).join(' · '))
const conflict=computed(()=>{
  if(!lessons||deleting.value||!modal.value) return ''
  const f=form.value
  const same=db.lessons.filter(x=>x.id!==f.id&&x.semester===f.semester&&x.weekday===f.weekday&&x.lesson_no===Number(f.lesson_no))
  return ['group','teacher','room'].filter(k=>same.some(x=>x[k]===f[k])).map(k=>titles[k]).join(', ')
})
async function submit(){
  const {id,...body}=form.value
  const url='/api/'+kind+'/'
  if(deleting.value) await api.delete(url+id+'/' + (kind==='students'?'?confirm=yes':''))
  else{
    for(const k of fields[kind]){
      if(typeof body[k]==='string') body[k]=body[k].trim()
      if(k!=='home_room'&&!body[k]) throw Error('Заполните поле «'+titles[k]+'»')
    }
    if(id) await api.put(url+id+'/',body)
    else await api.post(url,body)
  }
  modal.value=false
  await reload()
}
function drill(row){
  router.push(kind==='groups'?{path:'/students',query:{group:row.id}}:{path:'/assignments',query:{teacher:row.id}})
}
</script>
<template>
  <div class="bar">
    <div><span class="kicker">{{lessons?'Учебная неделя':'Справочник'}}</span>
      <h2>{{lessons&&!filter.semester?'Выбор семестра':'Записей в таблице · '+rows.length}}</h2></div>
    <v-btn v-if="editAllowed" color="primary" prepend-icon="mdi-plus" @click="open()">Добавить</v-btn>
    <v-chip v-else variant="tonal">Только просмотр</v-chip>
  </div>
  <section class="panel">
    <div class="filters">
      <v-select v-for="k in filters" :key="k" v-model="filter[k]" :items="options(k)" :label="titles[k]" :clearable="k!=='semester'"/>
      <v-text-field :model-value="search" label="Поиск" prepend-inner-icon="mdi-magnify" clearable @click:clear="search=''" @update:model-value="v=>search=v||''"/>
    </div>
    <p v-if="lessons&&!filter.semester" class="empty">Выберите семестр для просмотра занятий.</p>
    <v-table v-else hover>
      <thead><tr><th v-for="k in columns" :key="k">{{titles[k]}}</th><th v-if="editAllowed||kind==='teachers'">Действия</th></tr></thead>
      <tbody>
        <tr v-for="row in rows" :key="row.id">
          <td v-for="k in columns" :key="k">{{cell(row,k)}}</td>
          <td v-if="editAllowed||kind==='teachers'" class="actions">
            <v-btn v-if="(kind==='groups'&&dean)||kind==='teachers'" size="small" color="primary" variant="text" @click="drill(row)">{{kind==='groups'?'Состав':'Назначения'}}</v-btn>
            <template v-if="editAllowed">
              <v-btn icon="mdi-pencil-outline" title="Изменить" size="small" variant="text" @click="open(row)"/>
              <v-btn icon="mdi-trash-can-outline" title="Удалить" size="small" color="error" variant="text" @click="open(row,true)"/>
            </template>
          </td>
        </tr>
      </tbody>
    </v-table>
    <p v-if="!rows.length&&(!lessons||filter.semester)" class="empty">Записей нет. Измените условия поиска{{editAllowed?' или добавьте запись':''}}.</p>
  </section>
  <v-dialog v-model="modal" max-width="510" :persistent="busy">
    <form class="panel" @submit.prevent="run(submit,deleting?'Запись удалена':'Сохранено')">
      <h2>{{deleting?'Удалить запись?':names[kind]}}</h2>
      <template v-if="deleting">
        <p>{{summary}}</p>
        <v-alert v-if="kind==='students'" type="warning" variant="tonal">Вместе со студентом удалятся все его оценки. Отменить удаление нельзя.</v-alert>
      </template>
      <template v-else>
        <template v-for="k in fields[kind]" :key="k">
          <v-select v-if="options(k)" v-model="form[k]" :label="titles[k]" :clearable="k==='home_room'"
            :items="options(k,lessons?form.teacher:null)" :disabled="lessons&&k==='subject'&&!form.teacher"
            no-data-text="Нет доступных записей" @update:model-value="()=>{if(k==='teacher') form.subject=null}"/>
          <v-text-field v-else v-model="form[k]" :label="titles[k]" required
            :type="k.endsWith('_on')?'date':['course','lesson_no'].includes(k)?'number':'text'" :min="['course','lesson_no'].includes(k)?1:undefined"/>
        </template>
        <v-alert v-if="conflict" variant="tonal" type="warning">В это время уже заняты следующие ресурсы — {{conflict}}.</v-alert>
      </template>
      <div class="bar">
        <v-btn variant="text" :disabled="busy" @click="modal=false">Отмена</v-btn>
        <v-btn type="submit" :color="deleting?'error':'primary'" :loading="busy" :disabled="!!conflict">{{deleting?'Удалить':'Сохранить'}}</v-btn>
      </div>
    </form>
  </v-dialog>
</template>

