<script setup>
const props = defineProps({
  fields: Array,
  modelValue: Object,
})

const emit = defineEmits(['update:modelValue'])

function update(key, value) {
  emit('update:modelValue', {
    ...props.modelValue,
    [key]: value,
  })
}
</script>

<template>
  <v-text-field
    v-for="field in fields"
    :key="field.key"
    :model-value="modelValue[field.key]"
    :label="field.title"
    :type="field.type || 'text'"
    variant="outlined"
    @update:model-value="update(field.key, $event)"
  />
</template>
