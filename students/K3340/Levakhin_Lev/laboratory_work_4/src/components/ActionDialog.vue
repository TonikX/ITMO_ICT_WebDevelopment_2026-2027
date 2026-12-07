<script setup>
import { ref } from 'vue'
const props = defineProps({ title: String, note: String, action: Function, options: Array, danger: Boolean })
const emit = defineEmits(['close', 'done'])
const selected = ref(null)
const error = ref('')
const busy = ref(false)

async function submit() {
  busy.value = true
  error.value = ''
  try {
    await props.action(selected.value)
    emit('done')
  } catch (failure) {
    error.value = failure.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <v-dialog :model-value="true" :persistent="busy" max-width="480"
    aria-labelledby="action-heading" @update:model-value="!$event && emit('close')">
    <v-card class="dialog-card">
      <h2 id="action-heading">{{ title }}</h2>
      <p v-if="note" class="muted mt-2 mb-4">{{ note }}</p>
      <form @submit.prevent="submit">
        <v-select v-if="options" v-model="selected" :items="options" label="Вольер при заселении" />
        <v-alert v-if="error" type="error" variant="tonal">{{ error }}</v-alert>
        <div class="dialog-actions">
          <v-btn variant="text" :disabled="busy" @click="emit('close')">Отмена</v-btn>
          <v-btn type="submit" :color="danger ? 'error' : 'primary'" :loading="busy" :disabled="options && !selected">
            {{ danger ? 'Удалить' : 'Подтвердить' }}
          </v-btn>
        </div>
      </form>
    </v-card>
  </v-dialog>
</template>
