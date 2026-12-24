<script setup lang="ts" generic="T">
import type { Column } from '@/types/ui'

defineProps<{
  rows: T[]
  columns: Column<T>[]
  rowKey: (row: T) => string | number
  label: string
}>()
defineSlots<{ actions?(props: { row: T }): unknown }>()
</script>

<template>
  <v-table class="record-table">
    <caption class="table-caption">
      {{ label }}
    </caption>
    <thead>
      <tr>
        <th v-for="column in columns" :key="column.title" scope="col">{{ column.title }}</th>
        <th v-if="$slots.actions" scope="col">Действия</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="row in rows" :key="rowKey(row)">
        <td v-for="column in columns" :key="column.title">{{ column.value(row) }}</td>
        <td v-if="$slots.actions">
          <div class="table-actions"><slot name="actions" :row="row" /></div>
        </td>
      </tr>
    </tbody>
  </v-table>
</template>
