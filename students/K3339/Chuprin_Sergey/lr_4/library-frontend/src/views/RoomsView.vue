<script setup>
import CrudTable from '../components/CrudTable.vue'

const fields = [
  {
    key: 'name',
    label: 'Название зала',
  },
  {
    key: 'number',
    label: 'Номер зала',
    type: 'number',
    min: 1,
    max: 2147483647,
  },
  {
    key: 'capacity',
    label: 'Вместимость',
    type: 'number',
    min: 1,
    max: 2147483647,
  },
]
</script>

<template>
  <v-container fluid>
    <h1 class="mb-4">Читальные залы</h1>

    <CrudTable
      title="Список читальных залов"
      endpoint="api/rooms/"
      :fields="fields"
    />
  </v-container>
</template>
