<script setup>
import { nextTick, onMounted, reactive, ref } from 'vue'
import { messageForError } from '../api.js'

const props = defineProps({
  title: { type: String, required: true }, fields: { type: Array, default: () => [] },
  initial: { type: Object, default: () => ({}) }, options: { type: Object, default: () => ({}) },
  problem: String, task: { type: Function, required: true },
  button: { type: String, default: 'Сохранить' },
})
const emit = defineEmits(['close', 'saved'])
const values = reactive(Object.fromEntries(props.fields.map(field => [field.key, props.initial[field.key] ?? ''])))
const dialog = ref()
const saving = ref(false)
const error = ref('')
let returnFocus

onMounted(async () => {
  returnFocus = document.activeElement
  await nextTick()
  dialog.value.showModal()
})

function close() {
  if (saving.value) return
  dialog.value.close()
  returnFocus?.focus()
  emit('close')
}

async function submit() {
  error.value = ''
  const body = {}
  for (const field of props.fields) {
    const raw = values[field.key]
    const value = typeof raw === 'string' ? raw.trim() : raw
    if (field.required && value === '') {
      error.value = 'Заполните поле «' + field.label + '».'
      return
    }
    if (value !== '' || !field.omitEmpty) body[field.key] = field.type === 'number' ? Number(value) : value
  }
  saving.value = true
  try {
    const result = await props.task(body)
    saving.value = false
    close()
    emit('saved', result)
  } catch (problem) {
    error.value = messageForError(problem, Object.fromEntries(props.fields.map(field => [field.key, field.label])))
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <dialog ref="dialog" aria-labelledby="dialog-title" @cancel.prevent="close">
    <h2 id="dialog-title">{{ title }}</h2>
    <p v-if="problem">{{ problem }}</p>
    <form @submit.prevent="submit">
      <fieldset :disabled="saving" style="border: 0" class="cols">
        <label v-for="field in fields" :key="field.key" class="field">
          {{ field.label }}
          <select v-if="field.type === 'select'" v-model="values[field.key]" :required="field.required">
            <option value="">{{ field.required ? 'Выберите значение' : 'Без изменений' }}</option>
            <option v-for="option in (field.options || options[field.source] || [])" :key="option.value" :value="option.value">{{ option.label }}</option>
          </select>
          <input v-else v-model="values[field.key]" :type="field.type || 'text'" :required="field.required"
            :maxlength="field.max" :min="field.min" :max="field.type === 'date' ? new Date().toISOString().slice(0, 10) : undefined">
        </label>
      </fieldset>
      <v-alert v-if="error" type="error" variant="tonal" class="error">{{ error }}</v-alert>
      <div class="toolbar mt-4">
        <v-btn type="submit" color="primary" :loading="saving">{{ button }}</v-btn>
        <v-btn type="button" variant="text" :disabled="saving" @click="close">Отмена</v-btn>
      </div>
    </form>
  </dialog>
</template>
