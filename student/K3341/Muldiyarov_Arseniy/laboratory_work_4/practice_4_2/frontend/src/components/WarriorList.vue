<template>
  <v-table v-if="warriors.length">
    <thead><tr><th>ID</th><th>Имя</th><th>Раса</th></tr></thead>
    <tbody>
      <tr v-for="warrior in warriors" :key="warrior.id">
        <td>{{ warrior.id }}</td><td>{{ warrior.name }}</td>
        <td>{{ labels[warrior.race] || warrior.race }}</td>
      </tr>
    </tbody>
  </v-table>
  <p v-else class="text-medium-emphasis py-5">Воинов пока нет.</p>
</template>
<script>
export default {
  name: 'WarriorList',
  props: { warriors: { type: Array, required: true } },
  data() { return { labels: { s: 'student', d: 'developer', t: 'teamlead' } } },
}
</script>
