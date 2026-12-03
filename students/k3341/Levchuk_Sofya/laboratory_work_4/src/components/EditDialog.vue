<script setup>
import { reactive, ref, watch } from 'vue'
import { errorText, save } from '../api'

const props = defineProps({
  modelValue: Boolean,
  title: String,
  resource: String,
  fields: Array,
  record: { type: Object, default: () => ({}) },
  fixed: { type: Object, default: () => ({}) },
  validate: Function,
  prepare: Function,
})
const emit = defineEmits(['update:modelValue', 'saved'])
const values = reactive({})
const error = ref('')
const saving = ref(false)
const form = ref(null)

watch(() => props.modelValue, (open) => {
  if (!open) return
  error.value = ''
  for (const key of Object.keys(values)) delete values[key]
  for (const field of props.fields) {
    const emptyValue = field.items ? null : ''
    values[field.key] = props.record[field.key] ?? field.default ?? emptyValue
  }
})

async function submit() {
  if (saving.value) return
  saving.value = true
  const result = await form.value.validate()
  if (!result.valid) {
    saving.value = false
    return
  }
  error.value = props.validate?.(values) || ''
  if (error.value) {
    saving.value = false
    return
  }
  let payload = { ...values, ...props.fixed }
  for (const field of props.fields) {
    if (payload[field.key] === '' && field.nullable) payload[field.key] = null
  }
  if (props.prepare) payload = props.prepare(payload)
  try {
    const { data } = await save(props.resource, payload, props.record.id)
    emit('update:modelValue', false)
    emit('saved', data)
  } catch (err) {
    error.value = errorText(err)
  } finally {
    saving.value = false
  }
}

function rules(field) {
  const checks = []
  if (field.required) checks.push((value) => String(value ?? '').trim().length > 0 || 'Заполни поле')
  if (field.type === 'number') checks.push((value) => !value || Number(value) >= 0 || 'Укажи неотрицательное число')
  return checks
}
</script>

<template>
  <v-dialog
    :model-value="modelValue"
    max-width="640"
    :persistent="saving"
    @update:model-value="emit('update:modelValue', $event)"
  >
    <v-card class="pa-6">
      <h2 class="section-title">
        {{ title }}
      </h2>
      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>
      <v-form ref="form" :disabled="saving" @submit.prevent="submit">
        <template v-for="field in fields" :key="field.key">
          <v-autocomplete
            v-if="field.items"
            v-model="values[field.key]"
            :label="field.label"
            :items="field.items"
            item-title="title"
            item-value="value"
            :rules="rules(field)"
            :clearable="!field.required"
          />
          <v-textarea
            v-else-if="field.type === 'textarea'"
            v-model="values[field.key]"
            :label="field.label"
            :rules="rules(field)"
            rows="3"
            variant="outlined"
          />
          <v-text-field
            v-else
            v-model="values[field.key]"
            :label="field.label"
            :type="field.type || 'text'"
            :rules="rules(field)"
            :maxlength="field.maxlength"
            :min="field.type === 'number' ? 0 : undefined"
            :step="field.type === 'number' ? '0.01' : undefined"
          />
        </template>
        <div class="form-actions">
          <v-btn variant="text" :disabled="saving" @click="emit('update:modelValue', false)">
            Отмена
          </v-btn>
          <v-btn type="submit" color="primary" :loading="saving">
            Сохранить
          </v-btn>
        </div>
      </v-form>
    </v-card>
  </v-dialog>
</template>
