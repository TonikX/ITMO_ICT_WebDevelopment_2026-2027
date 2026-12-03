<script setup>
defineProps({ warriors: Array })
const races = { s: 'Студент', d: 'Разработчик', t: 'Тимлид' }
</script>

<template>
  <table>
    <thead>
      <tr>
        <th>
          Имя
        </th>
        <th>
          Тип
        </th>
        <th>
          Уровень
        </th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="warrior in warriors" :key="warrior.id">
        <td>
          {{ warrior.name }}
        </td>
        <td>
          {{ races[warrior.race] }}
        </td>
        <td>
          {{ warrior.level }}
        </td>
      </tr>
      <tr v-if="!warriors.length">
        <td colspan="3">
          Воинов пока нет
        </td>
      </tr>
    </tbody>
  </table>
</template>
