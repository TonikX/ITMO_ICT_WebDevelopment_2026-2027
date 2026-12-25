<template>
  <div v-for="warrior in warriors" :key="warrior.id">
    <p>Имя: {{ warrior.name }}</p>
    <p>Раса: {{ warrior.race }}</p>
    <hr>
  </div>
</template>

<script>
export default {
  props: {
    warriors: Array
  }
}
</script>