<script setup lang="ts">
import type { ApiError } from '@/types/api'
import ContentState from './ContentState.vue'

defineProps<{
  id: string
  title: string
  loading: boolean
  error: ApiError | null
  empty?: boolean
  attempted: boolean
}>()
defineSlots<{ default(): unknown; parameters?(): unknown }>()
</script>

<template>
  <section :id="id" class="report panel">
    <h2>{{ title }}</h2>
    <div v-if="$slots.parameters" class="report-parameters"><slot name="parameters" /></div>
    <ContentState
      :loading="loading"
      :error="error"
      :empty="empty"
      :attempted="attempted"
      :field-errors="!$slots.parameters"
    >
      <slot />
    </ContentState>
  </section>
</template>
