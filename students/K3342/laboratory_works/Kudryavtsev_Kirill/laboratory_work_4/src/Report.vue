<script setup>
import { onMounted, ref } from 'vue'
import { api, sessionDate } from './api'

const report = ref(null)
const error = ref('')

onMounted(async () => {
  try {
    report.value = await api('reports/latest-session/')
  } catch (e) {
    error.value = e.message
  }
})
</script>

<template>
  <h1>Отчёт по последним торгам</h1>
  <p v-if="error" role="alert">{{ error }}</p>
  <p v-else-if="!report">Загрузка…</p>
  <p v-else-if="!report.session" class="panel empty">Торгов пока нет.</p>
  <section v-else class="sheet">
    <div class="row pad">
      <h2>{{ sessionDate(report.session.started_at) }} МСК</h2>
      <RouterLink class="link" :to="'/trades?session=' + report.session.id">Открыть торги</RouterLink>
    </div>
    <p v-if="!report.items.length" class="empty">На этих торгах пока нет партий.</p>
    <table v-else>
      <thead>
        <tr><th>Партия</th><th>Код</th><th>Товар</th><th>Производитель</th><th class="num">Количество</th></tr>
      </thead>
      <tbody>
        <tr v-for="item in report.items" :key="item.lot_number + ':' + item.product_code">
          <td>{{ item.lot_number }}</td><td>{{ item.product_code }}</td><td>{{ item.product_name }}</td>
          <td>{{ item.manufacturer }}</td><td class="num">{{ item.quantity.toLocaleString('ru-RU') }} {{ item.unit }}</td>
        </tr>
      </tbody>
      <tfoot>
        <tr>
          <td colspan="3">Различных наименований: {{ report.name_count }}</td>
          <td>Итого</td>
          <td class="num"><div v-for="total in report.totals" :key="total.unit">
            {{ total.amount.toLocaleString('ru-RU') }} {{ total.unit }}
          </div></td>
        </tr>
      </tfoot>
    </table>
  </section>
</template>
