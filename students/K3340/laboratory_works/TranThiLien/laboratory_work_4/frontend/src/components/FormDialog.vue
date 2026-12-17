<template>
  <v-dialog :model-value="modelValue" :max-width="width" persistent @update:model-value="close">
    <v-card>
      <v-card-title class="pt-4 px-6">{{ title }}</v-card-title>
      <v-card-subtitle v-if="subtitle" class="px-6">{{ subtitle }}</v-card-subtitle>
      <v-form ref="formRef" @submit.prevent="submit">
        <v-card-text class="px-6">
          <v-alert v-if="error" type="error" variant="tonal" density="compact" class="mb-4">
            {{ error }}
          </v-alert>
          <slot />
        </v-card-text>
        <v-card-actions class="px-6 pb-4">
          <v-spacer />
          <v-btn variant="text" @click="close">Отмена</v-btn>
          <v-btn type="submit" color="primary" variant="flat" :loading="loading">
            {{ submitText }}
          </v-btn>
        </v-card-actions>
      </v-form>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  modelValue: Boolean,
  title: { type: String, required: true },
  subtitle: String,
  submitText: { type: String, default: 'Сохранить' },
  loading: Boolean,
  error: String,
  width: { type: [Number, String], default: 560 },
})
const emit = defineEmits(['update:modelValue', 'submit'])
const formRef = ref(null)

async function submit() {
  const { valid } = await formRef.value.validate()
  if (valid) emit('submit')
}

function close() {
  emit('update:modelValue', false)
}
</script>
