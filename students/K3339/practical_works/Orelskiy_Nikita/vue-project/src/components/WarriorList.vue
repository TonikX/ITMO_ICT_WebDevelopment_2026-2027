<template>
  <p v-if="!warriors.length">Список пока пуст.</p>
  <table v-else>
    <thead><tr><th>Имя</th><th>Раса</th><th v-if="showLevel">Уровень</th></tr></thead>
    <tbody>
      <tr v-for="warrior in warriors" :key="warrior.id">
        <td>{{ warrior.name }}</td>
        <td>{{ races[warrior.race] }}</td>
        <td v-if="showLevel">{{ warrior.level }}</td>
      </tr>
    </tbody>
  </table>
</template>

<script>
import { races } from '../api'

export default {
  props: { warriors: { type: Array, required: true } },
  computed: {
    showLevel() {
      return this.warriors.every(warrior => 'level' in warrior)
    }
  },
  data() {
    return { races }
  }
}
</script>
