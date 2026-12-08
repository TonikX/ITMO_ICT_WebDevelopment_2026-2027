<script setup>
defineProps({ warriors: { type: Array, required: true } })
const races = { s: 'Студент', d: 'Разработчик', t: 'Тимлид' }
</script>

<template>
  <p v-if="!warriors.length">В списке пока нет воинов.</p>
  <ul v-else>
    <li v-for="warrior in warriors" :key="warrior.id">
      <strong>{{ warrior.name }}</strong> · {{ races[warrior.race] }} · уровень {{ warrior.level }}
    </li>
  </ul>
</template>
