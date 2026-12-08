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
    <v-table v-else class="record-table" :aria-label="title">
      <thead>
        <tr><th v-for="header in headers" :key="header" scope="col">{{ header }}</th></tr>
      </thead>
      <tbody>
        <tr v-for="(row, index) in rows" :key="index">
          <td v-for="(value, column) in row" :key="column">{{ value ?? '—' }}</td>
        </tr>
      </tbody>
    </v-table>
  </div>
</template>
