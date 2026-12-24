<script setup lang="ts">
import { computed } from 'vue'
import type { ApiError } from '@/types/api'

const props = defineProps<{ error?: ApiError | null; includeFields?: boolean }>()
const messages = computed(() =>
  [
    props.error?.message,
    ...(props.includeFields ? Object.values(props.error?.fields ?? {}).flat() : []),
  ].filter(Boolean),
)
</script>

<template>
  <v-alert
    v-if="messages.length"
    type="error"
    :icon="false"
    variant="tonal"
    role="alert"
    class="mb-4"
  >
    <div v-for="(message, index) in messages" :key="index">{{ message }}</div>
  </v-alert>
</template>
