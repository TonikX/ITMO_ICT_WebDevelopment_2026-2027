<script>
export default { props: { warriors: Array } }
</script>
<template>
  <v-table>
    <thead><tr><th>Имя</th><th>Раса</th><th>Уровень</th><th>Профессия</th></tr></thead>
    <tbody><tr v-for="w in warriors" :key="w.id">
      <td>{{ w.name }}</td><td>{{ w.race }}</td><td>{{ w.level }}</td><td>{{ w.profession.title }}</td>
    </tr></tbody>
  </v-table>
</template>
