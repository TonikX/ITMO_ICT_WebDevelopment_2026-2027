<script setup>
defineProps({
  title: { type: String, required: true },
  headers: { type: Array, required: true },
  rows: { type: Array, required: true },
})
</script>

<template>
  <div class="result-section">
    <h2 class="mb-2">{{ title }}</h2>
    <p v-if="!rows.length">Записей нет.</p>
    <v-table v-else class="record-table stacked" :aria-label="title">
      <thead>
        <tr>
          <th v-for="header in headers" :key="header" scope="col">{{ header }}</th>
          <th v-if="$slots.actions" scope="col">Действия</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(row, index) in rows" :key="index">
          <td v-for="(value, column) in row" :key="column" :data-label="headers[column]">{{ value ?? '—' }}</td>
          <td v-if="$slots.actions" data-label="Действия"><div><slot name="actions" :index="index" /></div></td>
        </tr>
      </tbody>
    </v-table>
  </div>
</template>
