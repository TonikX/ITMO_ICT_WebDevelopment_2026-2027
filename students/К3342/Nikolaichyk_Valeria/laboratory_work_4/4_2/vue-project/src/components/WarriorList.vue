<template>
  <div class="warrior" v-for="(warrior, index) in warriors" :key="index">
    <div><strong>Имя:</strong> {{ warrior.name }}</div>
    <div><strong>Раса:</strong> {{ warrior.race }}</div>
  </div>
</template>

<script>
export default {
  props: {
    warriors: {
      type: Array,
      required: true
    }
  }
}
</script>

<style scoped>
.warrior {
  padding: 15px;
  border: 2px solid teal;
  margin-top: 15px;
}
</style>