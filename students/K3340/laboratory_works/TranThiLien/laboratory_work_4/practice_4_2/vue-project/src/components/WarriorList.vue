<template>
  <div class="warrior-list">
    <p v-if="!warriors.length">Воинов пока нет</p>
    <table v-else>
      <thead>
        <tr><th>ID</th><th>Имя</th><th>Раса</th><th>Уровень</th></tr>
      </thead>
      <tbody>
        <tr v-for="warrior in warriors" :key="warrior.id">
          <td>{{ warrior.id }}</td>
          <td><b>{{ warrior.name }}</b></td>
          <td>{{ raceTitle(warrior.race) }}</td>
          <td>{{ warrior.level }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
// Значения поля race модели Warrior (warriors_project, практика 3.2)
const RACES = { s: 'Студент', d: 'Разработчик', t: 'Тимлид' }

export default {
  name: 'WarriorList',
  props: {
    warriors: {
      type: Array,
      required: true,
    },
  },
  methods: {
    raceTitle(code) {
      return RACES[code] || code
    },
  },
}
</script>

<style scoped>
table {
  width: 100%;
  border-collapse: collapse;
}
th,
td {
  text-align: left;
  padding: 8px;
  border-bottom: 1px solid #eee;
}
</style>
