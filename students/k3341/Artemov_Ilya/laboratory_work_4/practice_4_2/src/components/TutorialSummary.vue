<script setup>
defineProps({ remaining: { type: Number, required: true } })
const emit = defineEmits(['toggle'])
</script>

<template>
  <p role="status"><slot>Список задач</slot> · Осталось: {{ remaining }}</p>
  <button type="button" @click="emit('toggle')">Переключить показ выполненных</button>
</template>
