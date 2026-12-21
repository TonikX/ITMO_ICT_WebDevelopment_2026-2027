<script setup>
import { computed, ref } from 'vue'
import { ChevronRight } from '@lucide/vue'
import { api, byId, data, money } from './api'

const queries = [
  { key: 'volume', title: 'Объём торгов', fields: ['Товар', 'Количество', 'Ед. изм.'] },
  { key: 'top-manufacturer', title: 'Наибольшая выручка', fields: ['Производитель', 'Выручка'] },
  { key: 'unoffered', title: 'Невыставленные товары', fields: ['Код', 'Товар', 'Производитель'] },
  { key: 'expired', title: 'Просроченные товары', fields: ['Партия', 'Код', 'Товар', 'Брокер', 'Контора'] },
  { key: 'salaries', title: 'Зарплаты брокеров', fields: ['Брокер', 'Зарплата'] },
]
const active = ref(queries[0])
const key = computed(() => active.value.key)
const needsOffice = computed(() => ['unoffered', 'salaries'].includes(key.value))
const office = ref(data.offices[0]?.id || '')
const start = ref('')
const end = ref('')
const month = ref('')
const rows = ref(null)
const error = ref('')
const busy = ref(false)

function reset() {
  rows.value = null
  error.value = ''
}

function cells(row) {
  switch (key.value) {
    case 'volume': return [row.name, row.amount.toLocaleString('ru-RU'), row.unit]
    case 'top-manufacturer': return [row.name, money(row.revenue)]
    case 'unoffered': return [row.product_code, row.product_name, byId('manufacturers', row.manufacturer)?.manufacturer_name]
    case 'expired': return [row.lot_number, row.product_code, row.product_name, row.full_name, row.office]
    case 'salaries': return [row.full_name, money(row.salary)]
  }
}

async function run() {
  reset()
  const params = new URLSearchParams()
  if (key.value === 'volume') params.set('until', end.value)
  if (key.value === 'top-manufacturer') {
    params.set('start', start.value)
    params.set('end', end.value)
  }
  if (needsOffice.value) params.set('office', office.value)
  if (key.value === 'salaries') {
    const [year, number] = month.value.split('-')
    params.set('year', year)
    params.set('month', number)
  }
  busy.value = true
  try {
    rows.value = await api('reports/' + key.value + '/?' + params)
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <h1>Аналитика</h1>
  <div class="workspace">
    <aside>
      <button v-for="query in queries" :key="query.key" :class="{ chosen: key === query.key }"
        :disabled="busy" @click="active = query; reset()">
        {{ query.title }}<ChevronRight :size="16" />
      </button>
    </aside>
    <section class="sheet">
      <div class="pad">
        <h2>{{ active.title }}</h2>
        <p v-if="key === 'unoffered'" class="note">Товары, которые брокеры этой конторы ни разу не выставляли.</p>
        <p v-if="key === 'expired'" class="note">Срок хранения истёк до даты отгрузки.</p>
        <p v-if="needsOffice && !data.offices.length" class="note">
          <RouterLink to="/brokers" class="link">Добавьте контору</RouterLink> для расчёта.
        </p>
        <form v-else @submit.prevent="run" @input="reset">
          <fieldset :disabled="busy" class="filters">
            <label v-if="key === 'volume'">По дату включительно<input type="date" required v-model="end"></label>
            <template v-if="key === 'top-manufacturer'">
              <label>С<input type="date" required v-model="start"></label>
              <label>По<input type="date" required v-model="end" :min="start"></label>
            </template>
            <label v-if="needsOffice">Контора
              <select v-model="office" required>
                <option v-for="o in data.offices" :key="o.id" :value="o.id">{{ o.office_name }}</option>
              </select>
            </label>
            <label v-if="key === 'salaries'">Месяц<input type="month" v-model="month" placeholder="ГГГГ-ММ" pattern="[0-9]{4}-(0[1-9]|1[0-2])" required></label>
            <v-btn type="submit" :loading="busy">Показать</v-btn>
          </fieldset>
        </form>
        <p v-if="error" role="alert">{{ error }}</p>
      </div>
      <p v-if="rows && !rows.length" class="empty">По этому запросу нет данных.</p>
      <table v-if="rows?.length">
        <thead><tr><th v-for="field in active.fields" :key="field">{{ field }}</th></tr></thead>
        <tbody>
          <tr v-for="(row, i) in rows" :key="i">
            <td v-for="(value, j) in cells(row)" :key="j">{{ value }}</td>
          </tr>
        </tbody>
      </table>
    </section>
  </div>
</template>
