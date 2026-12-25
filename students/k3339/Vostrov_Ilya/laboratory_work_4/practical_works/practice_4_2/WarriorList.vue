<script setup>
defineProps({ warriors: Array })
</script>
<template>
  <p v-if="!warriors.length">Нет записей</p>
  <p v-for="w in warriors" :key="w.id">{{ w.name }} · {{ w.race }}</p>
</template>
