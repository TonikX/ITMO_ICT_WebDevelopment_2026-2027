<script setup>
import { computed, ref } from 'vue'
const onlyFree = ref(false)
const rooms = ref([
  { number: 101, occupied: false },
  { number: 102, occupied: true },
  { number: 201, occupied: false },
])
const visible = computed(() => rooms.value.filter((r) => !onlyFree.value || !r.occupied))
</script>
<template>
  <main>
    <h1>Номера гостиницы</h1>
    <label><input v-model="onlyFree" type="checkbox" /> Только свободные</label>
    <p v-for="room in visible" :key="room.number">
      № {{ room.number }} · {{ room.occupied ? 'Занято' : 'Свободно' }}
      <button @click="room.occupied = !room.occupied">
        {{ room.occupied ? 'Выселить' : 'Заселить' }}
      </button>
    </p>
    <p v-if="!visible.length">Свободных номеров нет</p>
  </main>
</template>
<style>
body {
  background: #eef5f1;
  color: #123a38;
  font: 16px system-ui;
}
main {
  max-width: 480px;
  margin: 10vh auto;
  padding: 24px;
  background: white;
  border-radius: 16px;
}
p {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
button {
  cursor: pointer;
  background: #116356;
  color: #fff;
  padding: 10px;
  border: none;
  border-radius: 8px;
}
</style>
