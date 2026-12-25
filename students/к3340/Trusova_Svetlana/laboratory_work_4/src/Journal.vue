<script setup>
import {computed,ref,watch,onUnmounted} from 'vue'
import {onBeforeRouteLeave} from 'vue-router'
import {db,api,busy,dirty,current,fullName,run,reload} from './store'
import {options,titles} from './catalog'
const pick=ref({semester:current.value, group:db.groups[0]?.id,subject:null})
const marks=ref({})
const subjects=computed(()=>options('subject').filter(s=>db.lessons.some(l=>
  l.group===pick.value.group&&l.semester===pick.value.semester&&l.subject===s.value)))
const rows=computed(()=>db.students.filter(x=>x.group===pick.value.group).map(x=>({
  ...x,grade:db.grades.find(g=>g.student===x.id&&g.semester===pick.value.semester&&g.subject===pick.value.subject)
})))
const entries=computed(()=>rows.value.filter(x=>marks.value[x.id]&&marks.value[x.id]!==x.grade?.mark)
  .map(x=>({student:x.id,mark:marks.value[x.id]})))
watch(entries,items=>dirty.value=!!items.length)
onUnmounted(()=>{dirty.value=false})
function discard(){marks.value=Object.fromEntries(rows.value.map(x=>[x.id,x.grade?.mark]))}
watch(subjects,list=>{
  if(!list.some(x=>x.value===pick.value.subject)) pick.value.subject=list[0]?.value
},{immediate:true})
watch(rows,discard,{immediate:true})
function allowLeave(){return !dirty.value||!entries.value.length||confirm('Отменить несохранённые изменения?')}
onBeforeRouteLeave(allowLeave)
async function save(){
  await api.post('/api/grades/batch/',{...pick.value,entries:entries.value})
  discard()
  await reload()
}
function remove(row){
  if(confirm('Удалить оценку за семестр у студента '+fullName(row)+'?'))
    run(async()=>{await api.delete('/api/grades/'+row.grade.id+'/');await reload()},'Оценка удалена')
}
</script>
<template>
  <div class="bar"><h2>Оценки за семестр</h2><v-btn to="/reports" variant="tonal" color="primary">К отчётам</v-btn></div>
  <section class="panel">
    <div class="filters">
      <v-select v-for="k in ['semester','group','subject']" :key="k" :label="titles[k]" :items="k==='subject'?subjects:options(k)" :model-value="pick[k]" :disabled="busy" @update:model-value="v=>{if(allowLeave())pick[k]=v}"/>
    </div>
    <p v-if="!pick.subject" class="empty">Выберите группу и семестр, в которых есть занятия.</p>
    <p v-else-if="!rows.length" class="empty">В группе пока нет студентов.</p>
    <template v-else>
      <v-table>
        <thead><tr><th>Студент</th><th>Оценка</th><th>Действия</th></tr></thead>
        <tbody><tr v-for="row in rows" :key="row.id">
          <td>{{fullName(row)}}</td>
          <td><v-btn-toggle v-model="marks[row.id]" color="primary" :mandatory="!!row.grade" density="compact" divided variant="outlined" :disabled="busy">
            <v-btn v-for="m in [2,3,4,5]" :key="m" :value="m" min-width="36">{{m}}</v-btn>
          </v-btn-toggle></td>
          <td><v-btn v-if="row.grade" icon="mdi-trash-can-outline" variant="text" title="Удалить оценку" color="error" :disabled="!!entries.length||busy" @click="remove(row)"/><span v-else>—</span></td>
        </tr></tbody>
      </v-table>
      <div class="bar mt-5">
        <v-btn variant="text" :disabled="!entries.length||busy" @click="discard">Отменить изменения</v-btn>
        <v-btn color="primary" :loading="busy" :disabled="!entries.length" @click="run(save,'Оценки сохранены')">Сохранить · {{entries.length}}</v-btn>
      </div>
    </template>
  </section>
</template>

