<script setup>
import { mdiChevronRight, mdiAccountMultipleOutline } from '@mdi/js'
import { statuses, dateTime, outcome } from '../format.js'
defineProps({ rows: Array, own: Number, history: Boolean })
</script>

<template>
  <div v-if="rows.length" class="ascent-list">
    <div class="ascent-row labels">
      <span>Вершина</span><span>Отделение</span><span>Старт по Москве</span><span>Статус</span>
      <span>{{ own ? (history ? 'Результат' : 'Мой результат') : 'Состав' }}</span>
    </div>
    <RouterLink v-for="row in rows" :key="row.id" :to="'/ascents/' + row.id" class="ascent-row">
      <strong>{{ row.mountain_name }}</strong>
      <span>{{ row.section_name }}</span>
      <span class="clock">{{ dateTime(row.actual_start || row.planned_start) }}<small v-if="!row.actual_start">По плану</small></span>
      <span class="status" :class="row.status">{{ statuses[row.status] }}</span>
      <span v-if="own">{{ outcome(row.participants.find(p => p.climber === own)?.individual_success) }}</span>
      <span v-else class="size"><v-icon :icon="mdiAccountMultipleOutline" size="18"/> {{ row.participants.length }}</span>
      <v-icon :icon="mdiChevronRight" size="20" />
    </RouterLink>
  </div>
  <p v-else class="empty">Восхождений нет</p>
</template>
