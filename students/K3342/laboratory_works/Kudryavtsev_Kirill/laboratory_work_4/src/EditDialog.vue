<script setup>
import { ref } from 'vue'
import { X } from '@lucide/vue'
import { api, loadData } from './api'

const props = defineProps({
  title: String, resource: String, record: Object, wide: Boolean,
})
const emit = defineEmits(['close', 'saved'])
const busy = ref(false)
const error = ref('')
const saved = ref(null)

async function submit() {
  if (busy.value) return
  busy.value = true
  error.value = ''
  try {
    if (!saved.value) {
      const { id, ...body } = props.record
      const path = props.resource + '/' + (id ? id + '/' : '')
      saved.value = await api(path, id ? 'PATCH' : 'POST', body)
    }
    await loadData()
    emit('saved', saved.value)
    emit('close')
  } catch (e) {
    error.value = saved.value ? 'Сохранено. Не удалось обновить список.' : e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <v-dialog :model-value="true" :persistent="busy" :max-width="wide ? 850 : 500"
    @update:model-value="emit('close')">
    <form class="modal stack" @submit.prevent="submit">
      <div class="row">
        <h2>{{ title }}</h2>
        <button type="button" class="icon" aria-label="Закрыть" :disabled="busy" @click="emit('close')"><X /></button>
      </div>
      <fieldset :disabled="busy || !!saved" class="stack"><slot /></fieldset>
      <p v-if="error" role="alert">{{ error }}</p>
      <div class="actions">
        <v-btn variant="text" :disabled="busy" @click="emit('close')">Отмена</v-btn>
        <v-btn type="submit" :loading="busy">{{ saved ? 'Обновить' : 'Сохранить' }}</v-btn>
      </div>
    </form>
  </v-dialog>
</template>
