const el = selector => document.querySelector(selector)
const valid = x => Number.isInteger(x.id) && typeof x.name==='string' && x.name.trim()
  && ['Студент','Разработчик','Тимлид'].includes(x.race) && Number.isInteger(x.level) && x.level>=0
let rows=[]
function render(){
  const q=el('#search').value.toLowerCase().trim(), race=el('#race').value
  const shown=rows.filter(x=>x.name.toLowerCase().includes(q)&&(!race||race===x.race))
  // filter возвращает новый массив, поэтому сортировка не меняет порядок в rows.
  if(el('#sort').checked) shown.sort((a,b)=>a.name.localeCompare(b.name,'ru'))
  el('p').textContent=shown.length?'Найдено '+shown.length:'Ничего не найдено'
  el('ul').replaceChildren()
  for(const x of shown){
    const li=document.createElement('li'),button=document.createElement('button')
    li.textContent=[x.name,x.race,'уровень '+x.level].join(' · ')
    button.textContent='Удалить'
    button.onclick=()=>{rows=rows.filter(y=>y.id!==x.id);render()}
    li.append(button)
    el('ul').append(li)
  }
}
async function load(){
  const response=await fetch('./warriors.json')
  if(!response.ok) throw Error('Ошибка загрузки '+response.status)
  const data=await response.json()
  if(!Array.isArray(data)||!data.every(valid)) throw Error('Неверные данные')
  rows=data
  render()
}
el('form button').disabled=true
load().then(()=>{
  el('form button').disabled=false
  el('div').oninput=render
}).catch(e=>el('p').textContent=e.message)
el('form').onsubmit=e=>{
  e.preventDefault()
  const data=Object.fromEntries(new FormData(e.target))
  const item={...data,id:Math.max(0,...rows.map(x=>x.id))+1,level:Number(data.level)}
  if(!valid(item)){el('p').textContent='Проверьте имя и уровень';return}
  rows.push(item)
  e.target.reset()
  render()
}
