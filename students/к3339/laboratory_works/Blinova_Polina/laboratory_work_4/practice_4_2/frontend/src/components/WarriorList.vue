<script>
export default {
  props: { warriors: { type: Array, required: true } },
}
</script>

<template>
  <p v-if="!warriors.length">Список пока пуст</p>
  <ul v-else class="ml-5">
    <li v-for="warrior in warriors" :key="warrior.id">
      {{ warrior.name }} — {{ warrior.race }}
    </li>
  </ul>
</template>
