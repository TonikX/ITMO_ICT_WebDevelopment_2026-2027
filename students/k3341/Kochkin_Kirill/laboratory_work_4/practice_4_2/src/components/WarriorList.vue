<template>
  <ul>
    <li v-for="warrior in warriors" :key="warrior.id">
      {{ warrior.name }} — {{ warrior.race }}
    </li>
  </ul>
</template>

<script>
export default {
  props: {
    warriors: {
      type: Array,
      required: true,
    },
  },
}
</script>