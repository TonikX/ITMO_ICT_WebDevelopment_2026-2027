import {db,days,fullName,period} from './store'

export const fields={
  groups:['code','course'],
  students:['last_name','first_name','group'],
  teachers:['last_name','first_name','home_room'],
  subjects:['name'],
  assignments:['teacher','subject'],
  rooms:['number'],
  semesters:['starts_on','ends_on'],
  lessons:['semester','group','weekday','lesson_no','teacher','subject','room']
}
export const names={
  groups:'Учебная группа',students:'Студент',teachers:'Преподаватель',subjects:'Дисциплина',
  assignments:'Назначение дисциплины',rooms:'Кабинет',semesters:'Семестр',lessons:'Занятие'
}
export const titles={
  last_name:'Фамилия',first_name:'Имя',group:'Группа',teacher:'Преподаватель',subject:'Дисциплина',
  home_room:'Закреплённый кабинет',room:'Кабинет',name:'Название',number:'Номер кабинета',
  semester:'Семестр',weekday:'День недели',lesson_no:'Урок',code:'Код группы',course:'Курс',
  starts_on:'Дата начала',ends_on:'Дата окончания',subjects:'Дисциплины',students:'Студентов'
}
export const dayOptions=days.map((title,i)=>({title,value:i+1}))
const lookup={
  group:['groups',x=>x.code],room:['rooms',x=>x.number],home_room:['rooms',x=>x.number],
  teacher:['teachers',fullName],subject:['subjects',x=>x.name],semester:['semesters',period]
}
export function options(key, teacher){
  if(key==='weekday') return dayOptions
  if(!lookup[key]) return null
  const [resource,label]=lookup[key]
  let rows=db[resource]
  if(key==='subject' && teacher) rows=db.teachers.find(t=>t.id===teacher)?.subjects||[]
  return rows.map(x=>({value:x.id,title:label(x)}))
}
export function cell(row,k){
  if(k==='subjects') return row.subjects.map(x=>x.name).join(', ')||'—'
  if(k==='students') return row.students?.length||0
  if(k.endsWith('_on')) return row[k].split('-').reverse().join('.')
  const list=options(k)
  return list ? list.find(x=>x.value===row[k])?.title||'—' : row[k]
}
