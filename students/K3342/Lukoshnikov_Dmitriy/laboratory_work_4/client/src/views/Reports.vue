<script setup>
import { ref, computed, watch } from 'vue'
import { api, db, find, date, num, money, path, errorText, today } from '../api'
import Grid from '../components/Grid.vue'

const types = [
  ['Последние торги','reports/latest-trading',[]],
  ['Объём товаров','analytics/product-quantity',['date']],
  ['Лидер по выручке','analytics/top-manufacturer',['start_date','end_date']],
  ['Невыставленные товары','analytics/unlisted-products',['office_id']],
  ['Просроченные товары','analytics/expired-products',[]],
  ['Зарплаты брокеров','analytics/broker-salary',['office_id','month']]
]
const labels = {date:'По дату включительно',start_date:'Начало периода',end_date:'Конец периода',office_id:'Контора',month:'Месяц'}
const last = [...db.sessions].filter(x=>x.status==='closed').map(x=>x.trading_on).sort().pop() || today()
const month = last.slice(0,7)
const end = new Date(Date.UTC(+month.slice(0,4),+month.slice(5),0)).toISOString().slice(0,10)
const fields = ref({date:end,start_date:month+'-01',end_date:end,office_id:db.offices[0]?.id || '',month})
const selected = ref(0)
const type = computed(()=>types[selected.value])
const result = ref(null)
const error = ref('')
const loading = ref(false)
const unit = 'product__unit__symbol'
const sets = [
  [],
  [['Вид товара','product__type__name'],['Количество',x=>num(x.total_quantity)],['Единица',unit]],
  [['Производитель','manufacturer__name'],['Выручка',x=>money(x.revenue)]],
  [['Код','code'],['Товар','name'],['Производитель',x=>find('manufacturers',x.manufacturer).name]],
  [['Партия','lot__lot_number'],['Код','product__code'],['Товар','product__name'],['Годен до',x=>date(x.expiry_date)],['Отгрузка',x=>date(x.lot__deal__shipped_on)],['Брокер','lot__broker__full_name'],['Контора','lot__broker__office__name']],
  [['Брокер','broker'],['Контора','office'],['Сделки',x=>money(x.total_deals)],['Комиссия',x=>money(x.commission)],['Взнос',x=>money(x.monthly_fee)],['Зарплата',x=>money(x.salary)]]
]
const details = [['Партия','lot__lot_number'],['Товар','product__name'],['Производитель','product__manufacturer__name'],['Количество',x=>num(x.quantity)],['Ед.',unit]]
const totals = [['Товар','product__name'],['Всего',x=>num(x.total_quantity)],['Ед.',unit]]
let version = 0
async function generate() {
  const request = ++version
  error.value = ''
  result.value = null
  loading.value = false
  const params = {}
  for (const k of type.value[2]) {
    if (!fields.value[k]) {
      error.value = 'Заполните поле «'+labels[k]+'»'
      return
    }
    params[k] = fields.value[k]+(k==='month'?'-01':'')
  }
  loading.value = true
  try {
    const {data} = await api.get(path+type.value[1]+'/',{params})
    if (version === request) result.value = selected.value===2 ? (data ? [data] : []) : data
  } catch(e) { if (version===request) error.value = errorText(e) }
  finally { if (version===request) loading.value = false }
}
function printReport() { window.print() }
watch(selected,generate,{immediate:true})
watch(fields, () => {
  version++
  result.value = null
  loading.value = false
  error.value = ''
}, {deep:true})
</script>
<template>
  <div class="heading"><h1>Аналитика и отчёты</h1><v-btn class="secondary" :disabled="!result" @click="printReport">Печать / PDF</v-btn></div>
  <div class="tabs">
    <button v-for="([title],i) in types" :key="title" @click="selected=i" :class="{active:selected===i}">{{ title }}</button>
  </div>
  <section class="stack reports">
    <div class="row"><h2>{{ type[0] }}</h2></div>
    <form class="row filters" @submit.prevent="generate">
      <label v-for="k in type[2]" :key="k">{{ labels[k] }}
        <select v-if="k==='office_id'" v-model="fields[k]" required><option v-for="o in db.offices" :key="o.id" :value="o.id">{{ o.name }}</option></select>
        <input v-else :type="k==='month'?'month':'date'" v-model="fields[k]" required>
      </label>
      <v-btn class="primary" type="submit" :loading="loading">Сформировать</v-btn>
    </form>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <template v-if="result && !selected">
      <div class="facts">
        <div><small>Сессия</small><b>{{ result.session_number }} · {{ date(result.trading_on) }}</b></div>
        <div><small>Партий</small><b>{{ result.lots_count }}</b></div>
        <div><small>Наименований</small><b>{{ result.product_names_count }}</b></div>
        <div><small>Суммарный объём</small><b>{{ result.total_by_units.map(x=>num(x.total_quantity)+' '+x[unit]).join(' · ') || '—' }}</b></div>
      </div>
      <h3>Состав партий</h3><Grid :cols="details" :rows="result.details"/>
      <h3>Итого по товарам</h3><Grid :cols="totals" :rows="result.totals_by_product"/>
    </template>
    <Grid v-else-if="result" :cols="sets[selected]" :rows="result" empty="По выбранным условиям записей нет"/>
  </section>
</template>
