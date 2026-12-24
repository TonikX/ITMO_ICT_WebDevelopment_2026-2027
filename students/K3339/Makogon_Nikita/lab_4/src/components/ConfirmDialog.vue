<script setup>
defineProps({
  modelValue: { type: Boolean, required: true },
  title: { type: String, default: 'Подтверждение' },
  message: { type: String, default: 'Вы уверены, что хотите выполнить это действие?' },
  confirmText: { type: String, default: 'Удалить' },
  confirmColor: { type: String, default: 'error' },
  loading: { type: Boolean, default: false },
})

const emit = defineEmits(['update:modelValue', 'confirm'])

function close() {
  emit('update:modelValue', false)
}
</script>

<template>
  <v-dialog :model-value="modelValue" max-width="440" @update:model-value="emit('update:modelValue', $event)">
    <v-card class="pa-2">
      <v-card-title class="text-h6">{{ title }}</v-card-title>
      <v-card-text class="text-body-2">{{ message }}</v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" :disabled="loading" @click="close">Отмена</v-btn>
        <v-btn :color="confirmColor" variant="flat" :loading="loading" @click="emit('confirm')">
          {{ confirmText }}
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>