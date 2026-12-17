<template>
  <div class="d-flex flex-wrap align-center ga-3 mb-5">
    <div class="flex-grow-1">
      <h1 class="text-h5 page-title">{{ title }}</h1>
      <div v-if="subtitle" class="text-body-2 text-medium-emphasis mt-1">{{ subtitle }}</div>
    </div>
    <slot />
  </div>
</template>

<script setup>
defineProps({
  title: { type: String, required: true },
  subtitle: String,
})
</script>
