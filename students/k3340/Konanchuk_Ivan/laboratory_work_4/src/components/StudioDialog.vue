<script setup>
defineProps({
  modelValue: {
    type: Boolean,
    default: false,
  },
  title: {
    type: String,
    required: true,
  },
  maxWidth: {
    type: [Number, String],
    default: 480,
  },
});

const emit = defineEmits(["update:modelValue"]);

function close() {
  emit("update:modelValue", false);
}
</script>

<template>
  <v-dialog
    :model-value="modelValue"
    :max-width="maxWidth"
    width="94%"
    @update:model-value="emit('update:modelValue', $event)"
  >
    <div class="studio-dialog-card">
      <div class="line studio-dialog-head">
        <h2>{{ title }}</h2>
        <button type="button" class="dialog-close" aria-label="Закрыть" @click="close">
          <svg class="studio-icon" viewBox="0 0 24 24" aria-hidden="true">
            <path d="M6 6l12 12M18 6 6 18" />
          </svg>
        </button>
      </div>
      <div class="studio-dialog-body">
        <slot />
      </div>
    </div>
  </v-dialog>
</template>
