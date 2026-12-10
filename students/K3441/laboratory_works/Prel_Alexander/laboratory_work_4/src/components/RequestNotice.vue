<script setup>
defineProps({ state: Object })
</script>
<template>
  <p v-if="state.error" role="alert">{{ state.error }}</p>
  <p v-else-if="state.message" role="status">{{ state.message }}</p>
  <p v-else-if="state.busy" role="status">Загрузка…</p>
</template>
