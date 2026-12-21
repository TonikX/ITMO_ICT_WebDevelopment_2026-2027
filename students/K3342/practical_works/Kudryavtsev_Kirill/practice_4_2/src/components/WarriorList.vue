<template>
  <p v-if="!warriors.length">Список пока пуст.</p>
  <table v-else>
    <thead>
      <tr><th>Имя</th><th>Раса</th></tr>
    </thead>
    <tbody>
      <tr v-for="warrior in warriors" :key="warrior.id">
        <td>{{ warrior.name }}</td>
        <td>{{ races[warrior.race] }}</td>
      </tr>
    </tbody>
  </table>
</template>

<script>
export default {
  props: { warriors: { type: Array, required: true } },
  data() {
    return { races: { s: 'student', d: 'developer', t: 'teamlead' } }
  }
}
</script>
