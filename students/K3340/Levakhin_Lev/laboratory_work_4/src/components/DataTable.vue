<script setup>
defineProps({
  columns: { type: Array, required: true },
  rows: { type: Array, required: true },
  empty: { type: String, default: 'Записей пока нет' },
})
</script>

<template>
  <v-table v-if="rows.length" class="data-table">
    <thead><tr><th v-for="column in columns" :key="column.key" scope="col">{{ column.label }}</th></tr></thead>
    <tbody>
      <tr v-for="(row, index) in rows" :key="row.id ?? index">
        <td v-for="column in columns" :key="column.key">
          <slot :name="column.key" :row="row">{{ column.format ? column.format(row) : (row[column.key] ?? '—') }}</slot>
        </td>
      </tr>
    </tbody>
  </v-table>
  <div v-else class="empty-state">{{ empty }}</div>
</template>
