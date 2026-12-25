<template>
  <div class="warrior" v-for="(warrior, index) in warriors" :key="warrior.id ?? index">
    <div><strong>Имя:</strong> {{ warrior.name }}</div>
    <div><strong>Расса:</strong> {{ warrior.race }}</div>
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
</style>