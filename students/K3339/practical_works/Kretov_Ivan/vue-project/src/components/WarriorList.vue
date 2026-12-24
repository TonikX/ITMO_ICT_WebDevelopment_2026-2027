<template>
  <!-- v-for отображает массив; key сохраняет идентичность элементов списка. -->
  <div v-for="warrior in warriors" :key="warrior.id" class="warrior">
    <div><strong>Имя:</strong> {{ warrior.name }}</div>
    <div><strong>Раса:</strong> {{ warrior.race }}</div>
  </div>
</template>

<script>
export default {
  props: { // Props передают данные от родителя дочернему компоненту.
    warriors: {
      type: Array,
      required: true
    }
  }
}
</script>

<style scoped>
</style>