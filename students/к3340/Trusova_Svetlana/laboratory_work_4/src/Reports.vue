<script setup>
import {computed,ref,watch} from 'vue'
import {api,busy,db,current,run} from './store'
import {options,titles} from './catalog'
const lesson={lesson_no:'Урок',subject_name:'Дисциплина',teacher_name:'Преподаватель',room_number:'Кабинет'}
const reports={
  statement:['Сводная ведомость',['semester','group']],
  slot:['Занятие по номеру урока',['semester','group','weekday','lesson_no'],lesson],
  day:['Расписание на день',['semester','group','weekday'],lesson],
  teachers:['Преподаватели группы',['semester','group'],{last_name:'Фамилия',first_name:'Имя'}],
  groups:['Группы преподавателя по дисциплине',['semester','teacher','subject'],{code:'Группа',course:'Курс'}],
  counts:['Численность по курсам',['course','group'],{course:'Курс',students:'Студентов'}]
}
const kind=ref('statement'), result=ref(null)
const values=ref({semester:current.value,weekday:1,lesson_no:1})
const spec=computed(()=>reports[kind.value])
const optional=k=>kind.value==='counts'||(kind.value==='statement'&&k==='group')
const params=computed(()=>Object.fromEntries(spec.value[1].filter(k=>values.value[k]).map(k=>[k,values.value[k]])))
const missing=computed(()=>spec.value[1].some(k=>!optional(k)&&!values.value[k]))
watch([kind,params,()=>db.lessons],()=>result.value=null)
function request(download=false){
  run(async()=>{
    const url='/api/queries/'+(download?'xlsx':kind.value)+'/'
    const {data}=await api.get(url,{params:params.value,responseType:download?'blob':'json'})
    if(download){
      const a=document.createElement('a')
      a.href=URL.createObjectURL(data)
      a.download='Ведомость_'+values.value.semester+'.xlsx'
      a.click()
      setTimeout(()=>URL.revokeObjectURL(a.href),1000)
    }else result.value=kind.value==='slot'?(data.lesson===null?[]:[data]):data
  })
}
</script>
<template>
  <div class="bar"><h2>Отчёты заместителя декана</h2></div>
  <section class="panel">
    <v-select v-model="kind" label="Отчёт" :disabled="busy" :items="Object.entries(reports).map(([value,r])=>({value,title:r[0]}))"/>
    <div class="filters mt-5">
      <template v-for="k in spec[1]" :key="k">
        <v-select v-if="options(k)" v-model="values[k]" :items="options(k,k==='subject'?values.teacher:null)" :clearable="optional(k)" :disabled="busy"
          :label="titles[k]+(optional(k)?' (все по умолчанию)':'')" @update:model-value="()=>{if(k==='teacher') values.subject=null}"/>
        <v-text-field v-else v-model="values[k]" :label="titles[k]" type="number" min="1" :clearable="optional(k)" :disabled="busy"/>
      </template>
    </div>
    <div class="bar">
      <v-btn color="primary" :loading="busy" :disabled="missing" @click="request()">Сформировать</v-btn>
      <v-btn v-if="kind==='statement'" color="secondary" variant="tonal" prepend-icon="mdi-microsoft-excel" :disabled="busy||missing" @click="request(true)">Скачать Excel</v-btn>
    </div>
  </section>
  <p v-if="result&&!result.length" class="empty">По выбранным условиям записей нет.</p>
  <template v-else-if="result&&kind==='statement'">
    <section v-for="r in result" :key="r.group_id" class="panel mt-5">
      <div class="bar"><h2>{{r.group}} · {{r.course}} курс</h2><v-chip color="secondary">Средний балл {{r.average==null?'—':Number(r.average).toFixed(2).replace('.',',')}}</v-chip></div>
      <p class="mb-4">{{r.period}}</p>
      <v-table v-if="r.students.length">
        <thead><tr><th>Студент</th><th v-for="s in r.subjects" :key="s.id">{{s.name}}</th></tr></thead>
        <tbody><tr v-for="row in r.students" :key="row.id"><td>{{row.name}}</td><td v-for="(mark,i) in row.marks" :key="i">{{mark??'—'}}</td></tr></tbody>
      </v-table>
      <p v-else>В группе нет студентов.</p>
    </section>
  </template>
  <section v-else-if="result" class="panel mt-5">
    <v-table>
      <thead><tr><th v-for="(title,k) in spec[2]" :key="k">{{title}}</th></tr></thead>
      <tbody><tr v-for="(row,i) in result" :key="i"><td v-for="(title,k) in spec[2]" :key="k">{{row[k]}}</td></tr></tbody>
    </v-table>
  </section>
</template>
