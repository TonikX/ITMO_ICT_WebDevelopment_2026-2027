<script setup>
defineProps({
  description: { type: String, required: true },
})
</script>

<template>
  <v-card color="surface" class="section-placeholder">
    <v-card-text class="pa-6">
      <p>{{ description }}</p>
    </v-card-text>
  </v-card>
</template>
