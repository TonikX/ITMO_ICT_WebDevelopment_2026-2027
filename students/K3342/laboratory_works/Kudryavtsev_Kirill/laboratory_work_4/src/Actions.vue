<script setup>
import { ref } from 'vue'
import { Pencil, Trash2 } from '@lucide/vue'
import { api, loadData } from './api'

const props = defineProps({ resource: String, id: Number, name: String })
const emit = defineEmits(['edit', 'deleted'])
const busy = ref(false)

async function remove() {
  const suffix = props.resource === 'lots' ? ' вместе со всеми позициями' : ''
  if (!confirm('Удалить «' + props.name + '»' + suffix + '?')) return
  busy.value = true
  try {
    await api(props.resource + '/' + props.id + '/', 'DELETE')
    emit('deleted')
    await loadData()
  } catch (e) {
    alert(e.message)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="actions">
    <button type="button" class="icon" title="Изменить" :aria-label="'Изменить ' + name"
      :disabled="busy" @click="emit('edit')"><Pencil /></button>
    <button type="button" class="icon danger" title="Удалить" :aria-label="'Удалить ' + name"
      :disabled="busy" @click="remove"><Trash2 /></button>
  </div>
</template>
