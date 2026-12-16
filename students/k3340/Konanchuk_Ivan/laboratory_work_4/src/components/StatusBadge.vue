<script setup>
defineProps({
  tone: {
    type: String,
    default: "new", // new | in_progress | printing | completed | free | cancelled
  },
  label: {
    type: String,
    required: true,
  },
});
</script>

<template>
  <span class="status" :class="tone">{{ label }}</span>
</template>
