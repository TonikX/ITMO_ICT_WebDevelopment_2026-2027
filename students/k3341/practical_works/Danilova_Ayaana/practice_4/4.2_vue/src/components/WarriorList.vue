<template>
  
  <div v-for="warrior in warriors" :key="warrior.id" class="warrior">
    <div><strong>Имя:</strong> {{ warrior.name }}</div>
    <div><strong>Раса:</strong> {{ warrior.race }}</div>
  </div>
  <p v-if="warriors.length === 0">Список пуст — нажми «Получить список воинов»</p>
</template>

<script>
export default {
  name: 'WarriorList',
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
  border: 1px solid #ddd;
  border-radius: 6px;
  padding: .5rem .75rem;
  margin: .4rem 0;
}
</style>
