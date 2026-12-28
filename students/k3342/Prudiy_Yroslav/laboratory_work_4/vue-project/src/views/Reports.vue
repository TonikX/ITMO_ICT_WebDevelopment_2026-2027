<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { api, message } from '../api'
import { fullName, education, date } from '../catalog'

const monthly = useRoute().name==='monthly'
const now = new Date()
const month = ref(now.getFullYear()+'-'+String(now.getMonth()+1).padStart(2,'0'))
const result = ref(null), busy = ref(false), error = ref('')
async function load() {
  error.value=''
  busy.value=true
  result.value=null
  try {
    if(monthly) {
      const [year,m] = month.value.split('-')
      result.value = await api.get('/api/reports/monthly/',{params:{year,month:m}})
    } else {
      const [overdue,rare,young,stats] = await Promise.all(['overdue','rare-books','under-20','education'].map(k=>api.get('/api/analytics/'+k+'/')))
      result.value={overdue,rare,young,stats}
    }
  } catch(e) { error.value=message(e) }
  finally { busy.value=false }
}
onMounted(load)
</script>
<template>
  <form class="toolbar px-0 pt-0" @submit.prevent="load">
    <v-text-field v-if="monthly" v-model="month" type="month" label="Отчётный месяц" required :disabled="busy" @update:model-value="result=null"/>
    <v-btn color="primary" type="submit" prepend-icon="mdi-refresh" :loading="busy">{{ monthly?'Сформировать':'Обновить' }}</v-btn>
  </form>
  <v-alert v-if="error" type="error" variant="tonal">{{ error }}</v-alert>
  <v-progress-linear v-if="busy" indeterminate/>
  <template v-if="result && monthly">
    <v-card class="panel mb-5">
      <h2>Новых читателей за месяц — {{ result.new_readers }}</h2>
      <p v-for="h in result.halls" :key="h.id">{{ h.hall_number }} · {{ h.name }} — {{ h.new_readers }}</p>
    </v-card>
    <v-card class="panel">
      <h2>Фонд и читатели по дням</h2>
      <p class="mb-4">В каждой ячейке указано количество экземпляров и читателей на конец дня.</p>
      <v-table fixed-header height="500">
        <thead><tr><th>Дата</th><th v-for="h in result.halls" :key="h.id">{{ h.hall_number }} · {{ h.name }}</th><th>Вся библиотека</th></tr></thead>
        <tbody><tr v-for="d in result.days" :key="d.date">
          <td>{{ d.date.split('-').reverse().join('.') }}</td>
          <td v-for="h in d.halls" :key="h.hall">{{ h.copies }} / {{ h.readers }}</td>
          <td><b>{{ d.total.copies }} / {{ d.total.readers }}</b></td>
        </tr></tbody>
      </v-table>
    </v-card>
  </template>
  <template v-else-if="result">
    <div class="dual mb-5">
      <v-card class="panel">
        <h2>Активные читатели</h2>
        <div class="metric">{{ result.stats.total }}</div>
        <p>Из них младше 20 лет — {{ result.young.count }}</p>
      </v-card>
      <v-card class="panel">
        <h2>Образование</h2>
        <div v-for="(label,key) in education" :key="key" class="mb-2">
          <b class="float-right">{{ result.stats.percent[key] }}%</b>{{ label }}
          <v-progress-linear class="mt-1" :model-value="result.stats.percent[key]" :color="key==='academic_degree'?'#ad7532':'primary'" rounded height="6"/>
        </div>
        <small>Учёная степень учитывается отдельно.</small>
      </v-card>
    </div>
    <v-card class="panel mb-5">
      <h2>Держат книги больше месяца</h2>
      <p v-if="!result.overdue.length">Таких читателей нет</p>
      <p v-for="r in result.overdue" :key="r.id">{{ fullName(r) }} · {{ r.ticket_number }}</p>
    </v-card>
    <v-card class="panel">
      <h2>На руках · не более двух экземпляров в фонде</h2>
      <p v-if="!result.rare.length">Выдач нет</p>
      <v-table v-else>
        <thead><tr><th>Издание</th><th>Инв. номер</th><th>Читатель</th><th>Выдано</th></tr></thead>
        <tbody><tr v-for="l in result.rare" :key="l.id">
          <td>{{ l.copy.book.title }}</td><td>{{ l.copy.inventory_number }}</td>
          <td>{{ fullName(l.reader) }} · {{ l.reader.ticket_number }}</td><td>{{ date(l.issued_at) }}</td>
        </tr></tbody>
      </v-table>
    </v-card>
  </template>
</template>
