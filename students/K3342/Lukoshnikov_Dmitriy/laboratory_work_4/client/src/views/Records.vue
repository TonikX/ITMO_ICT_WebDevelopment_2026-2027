<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { groups } from '../router'
import { db, find, date, money, items, value, api, path, notice, errorText } from '../api'
import { columns, titles, single, cell, status } from '../schema'
import Grid from '../components/Grid.vue'
import Editor from '../components/Editor.vue'

const props = defineProps({name:String})
const router = useRouter()
const route = useRoute()
const search = ref('')
const filter = ref('')
const action = ref(null)
const group = groups.find(g=>g.includes(props.name))
const pageTitle = ['Товары и производители','Торги и партии','Сделки и выплаты','Брокеры и конторы'][groups.indexOf(group)]
const heading = computed(() => ({deals:'Заключить сделку',contributions:'Начислить взнос'})[props.name] || (single[props.name] ? '+ ' + single[props.name] : ''))
const selected = computed(() => db[props.name].find(x => x.id === Number(route.query.id)))
const editable = computed(() => !['deals','contributions'].includes(props.name) && single[props.name] && selected.value?.status!=='sold')
const nested = ref(null)
const rows = computed(() => {
  const title = search.value.toLowerCase().trim()
  const results = db[props.name].filter(x => (!filter.value || filter.value === x.status) && columns[props.name].some(([,k])=>String(status[cell(x,k)] || cell(x,k)).toLowerCase().includes(title)))
  return results.sort((a,b) => ['products','manufacturers','brokers','units','offices','product-types'].includes(props.name) ? a.id-b.id : b.id-a.id)
})
function open(name,row=null,data={}) {
  action.value = {name,row,data}
}
function select(name,row) {
  if (name.endsWith('payments')) router.push('/deals?id='+row.deal)
  else router.push('/'+name+'?id='+row.id)
}
function remove(name,row) {
  action.value = {name,row,remove:true,label:cell(row,columns[name][0][1])}
}
function close() {
  router.replace('/'+props.name)
}
async function loadDetails() {
  nested.value = null
  const x = selected.value
  if (!x || !['lots','manufacturers'].includes(props.name)) return
  const suffix = props.name === 'lots' ? 'details/' : 'products/'
  try {
    const result = await api.get(path+props.name+'/'+x.id+'/'+suffix)
    if (selected.value?.id === x.id) nested.value = result.data
  } catch(e) { notice.value = errorText(e) }
}
watch(selected,loadDetails,{immediate:true})
function saved(result) {
  const {name,remove,row} = action.value
  action.value = null
  if (name==='lot-items' || name==='ship' || name==='pay') return
  if (remove) close()
  else if (!row) select(name,result)
}
const selectedItems = computed(() => nested.value?.items?.map(x=>({...x,product:x.product.id})) || items(selected.value?.id))
const payments = t => db[t].filter(p=>p.deal===selected.value.id)
const brokerPayments = computed(() => db['broker-payments'].filter(p=>find('lots',find('deals',p.deal).lot).broker === selected.value?.id))
</script>
<template>
  <div class="heading">
    <h1>{{ pageTitle }}</h1>
    <v-btn v-if="heading" class="primary" @click="open(name)">{{ heading }}</v-btn>
  </div>
  <div class="tabs">
    <router-link v-for="g in group" :key="g" :to="'/'+g">{{ titles[g] }}</router-link>
  </div>
  <section class="records">
    <div class="tools row">
      <div class="search"><input v-model="search" placeholder="Поиск по таблице" type="search" aria-label="Поиск по таблице"></div>
      <select v-if="['sessions','lots'].includes(name)" v-model="filter" aria-label="Статус">
        <option value="">Все статусы</option>
        <option v-for="key in name==='lots'?['sold','offered']:['open','closed']" :key="key" :value="key">{{ status[key] }}</option>
      </select>
      <span class="muted push">Записей: {{ rows.length }}</span>
    </div>
    <Grid :cols="columns[name]" :rows="rows" clickable @select="select(name,$event)" :empty="search || filter ? 'Совпадений нет' : 'Записей пока нет'"/>
  </section>
  <v-dialog :model-value="!!selected" max-width="870" @update:model-value="!$event && close()">
    <section v-if="selected" class="dialog stack">
      <div class="row"><h2>{{ single[name] }} · {{ cell(selected,columns[name][0][1]) }}</h2><button class="push" aria-label="Закрыть карточку" @click="close">Закрыть</button></div>
      <div class="facts">
        <div v-for="[label,k,tag] in columns[name].slice(1)" :key="label">
          <small>{{ label }}</small><b>{{ tag || k==='status' ? status[cell(selected,k)] : cell(selected,k) }}</b>
        </div>
        <div v-if="name==='deals'"><small>Дата отгрузки</small><b>{{ date(selected.shipped_on) }}</b></div>
        <div v-if="name==='deals'"><small>Оплата</small><b>{{ find('lots',selected.lot).prepayment ? 'Предоплата' : 'При отгрузке' }}</b></div>
      </div>
      <template v-if="name==='manufacturers'">
        <h3>Товары производителя</h3>
        <Grid :cols="columns.products.filter((c,i)=>i!==2)" :rows="nested?.products || db.products.filter(x=>x.manufacturer===selected.id)" clickable @select="select('products',$event)"/>
        <v-btn class="secondary self" @click="open('products',null,{manufacturer:selected.id})">Добавить товар</v-btn>
      </template>
      <template v-if="name==='sessions'">
        <div class="row"><h3>Партии на торгах</h3><v-btn v-if="selected.status==='open'" class="secondary push" @click="open('lots',null,{session:selected.id})">Добавить партию</v-btn></div>
        <Grid :cols="columns.lots.filter((c,i)=>i!==1)" :rows="db.lots.filter(l=>l.session===selected.id)" clickable @select="select('lots',$event)"/>
      </template>
      <template v-if="name==='lots'">
        <div class="row"><h3>Состав партии</h3><v-btn v-if="editable" class="secondary push" @click="open('lot-items',null,{lot:selected.id})">Добавить товар</v-btn></div>
        <Grid :cols="columns['lot-items']" :rows="selectedItems">
          <template v-if="editable" #actions="{row}">
            <button aria-label="Изменить позицию" @click="open('lot-items',row,{lot:selected.id})">Изменить</button>
            <button class="red" aria-label="Удалить позицию" @click="remove('lot-items',row)">Удалить</button>
          </template>
        </Grid>
        <div class="row"><b>Итого {{ money(value(selected.id)) }}</b>
          <v-btn v-if="editable" class="primary push" :disabled="!selectedItems.length" @click="open('deals',null,{lot:selected.id})">Заключить сделку</v-btn>
          <span v-else class="muted push">Проданная партия доступна только для просмотра</span>
        </div>
      </template>
      <template v-if="name==='deals'">
        <h3>Комиссия брокера · 10%</h3>
        <Grid :cols="columns['broker-payments'].slice(1)" :rows="payments('broker-payments')"/>
        <h3>Выплаты производителям</h3>
        <Grid :cols="columns['manufacturer-payments'].slice(1)" :rows="payments('manufacturer-payments')"/>
        <div class="row">
          <v-btn class="secondary" @click="select('lots',find('lots',selected.lot))">Открыть партию</v-btn>
          <v-btn v-if="!selected.shipped_on" class="primary push" @click="open('ship',selected)">Оформить отгрузку</v-btn>
        </div>
      </template>
      <template v-if="name==='offices'">
        <h3>Брокеры конторы</h3><Grid :cols="columns.brokers" :rows="db.brokers.filter(b=>b.office===selected.id)" clickable @select="select('brokers',$event)"/>
      </template>
      <template v-if="name==='brokers'">
        <h3>Выплаты брокеру</h3><Grid :cols="columns['broker-payments'].filter((c,i)=>i!==1)" :rows="brokerPayments" clickable @select="select('broker-payments',$event)"/>
        <div class="row"><h3>Взносы</h3><v-btn class="secondary push" @click="open('contributions',null,{broker:selected.id})">Начислить взнос</v-btn></div>
        <Grid :cols="columns.contributions.slice(1)" :rows="db.contributions.filter(c=>c.broker===selected.id)" clickable @select="select('contributions',$event)"/>
      </template>
      <v-btn v-if="name==='contributions' && !selected.paid_on" class="primary self" @click="open('pay',selected)">Отметить оплату</v-btn>
      <div v-if="editable" class="row foot">
        <button class="red" @click="remove(name,selected)">Удалить</button>
        <v-btn class="secondary push" @click="open(name,selected)">Редактировать</v-btn>
      </div>
    </section>
  </v-dialog>
  <Editor :action="action" @close="action=null" @saved="saved"/>
</template>
