<script setup lang="ts">
import type { ApiError } from '@/types/api'
import ErrorAlert from './ErrorAlert.vue'

withDefaults(
  defineProps<{
    loading?: boolean
    error?: ApiError | null
    empty?: boolean
    attempted?: boolean
    fieldErrors?: boolean
  }>(),
  { attempted: true, fieldErrors: true },
)
</script>

<template>
  <div v-if="loading" class="content-state" role="status">
    <v-progress-circular indeterminate size="22" width="2" color="primary" />
    <span>Загрузка…</span>
  </div>
  <ErrorAlert v-else-if="error" :error="error" :include-fields="fieldErrors" />
  <div v-else-if="empty && attempted" class="content-state" role="status">
    Записи не найдены.
  </div>
  <slot v-else-if="attempted" />
</template>
