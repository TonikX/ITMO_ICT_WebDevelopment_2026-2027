<script setup>
defineProps({ loading: Boolean, error: String })
defineEmits(['retry'])
</script>

<template>
  <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка" class="mb-4" />
  <v-alert v-if="error" variant="tonal" type="error" class="mb-4">
    {{ error }}
    <template #append><v-btn variant="text" @click="$emit('retry')">Повторить</v-btn></template>
  </v-alert>
</template>
