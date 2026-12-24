<script setup lang="ts">
import type { Option } from '@/types/ui'

const model = defineModel<string>({ required: true })
const props = defineProps<{
  label: string
  type?: string
  options?: Option[]
  errors?: string[]
  hint?: string
  required?: boolean
  disabled?: boolean
  clearable?: boolean
  autocomplete?: string
  max?: number
  min?: number
}>()

function requiredRule(value: unknown): true | string {
  return !props.required || (typeof value === 'string' && value.trim() !== '') || 'Заполните поле.'
}
</script>

<template>
  <v-select
    v-if="options"
    :model-value="model || null"
    :label="label"
    :items="options"
    :error-messages="errors"
    :rules="[requiredRule]"
    :disabled="disabled"
    :clearable="clearable"
    :aria-required="required"
    @update:model-value="model = $event ?? ''"
  />
  <v-textarea
    v-else-if="type === 'textarea'"
    v-model="model"
    :label="label"
    :error-messages="errors"
    :disabled="disabled"
    rows="2"
  />
  <v-text-field
    v-else
    v-model="model"
    :label="label"
    :type="type ?? 'text'"
    :persistent-placeholder="type === 'date'"
    :error-messages="errors"
    :rules="[requiredRule]"
    :aria-required="required"
    :disabled="disabled"
    :autocomplete="autocomplete"
    :min="min"
    :max="max"
    :hint="hint"
    :persistent-hint="Boolean(hint)"
  />
</template>
