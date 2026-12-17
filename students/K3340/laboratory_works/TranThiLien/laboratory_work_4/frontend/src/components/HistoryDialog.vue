<template>
  <v-dialog :model-value="modelValue" max-width="600" @update:model-value="$emit('update:modelValue', $event)">
    <v-card>
      <v-card-title class="pt-4 px-6">История залов</v-card-title>
      <v-card-subtitle class="px-6">{{ title }}</v-card-subtitle>
      <v-card-text class="px-6">
        <v-progress-linear v-if="loading" indeterminate />
        <v-timeline v-else density="compact" side="end" truncate-line="both">
          <v-timeline-item
            v-for="h in history"
            :key="h.id"
            :dot-color="h.end_date ? 'grey' : 'success'"
            size="small"
          >
            <div class="font-weight-medium">{{ h.room }}</div>
            <div class="text-body-2 text-medium-emphasis">
              {{ formatDate(h.start_date) }} — {{ h.end_date ? formatDate(h.end_date) : 'по настоящее время' }}
            </div>
          </v-timeline-item>
        </v-timeline>
        <div v-if="!loading && !history.length" class="text-medium-emphasis">Записей нет</div>
      </v-card-text>
      <v-card-actions class="px-6 pb-4"><v-spacer /><v-btn @click="$emit('update:modelValue', false)">Закрыть</v-btn></v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { ref, watch } from 'vue'
import http from '@/api/http'
import { useNotifyStore } from '@/stores/notify'
import { formatDate } from '@/utils/format'

/** История размещения по залам: /api/copies/{id}/history/ или /api/readers/{id}/history/ */
const props = defineProps({
  modelValue: Boolean,
  title: String,
  url: String,
})
defineEmits(['update:modelValue'])

const notify = useNotifyStore()
const history = ref([])
const loading = ref(false)

watch(
  () => [props.modelValue, props.url],
  async ([open, url]) => {
    if (!open || !url) return
    loading.value = true
    try {
      history.value = (await http.get(url)).data
    } catch (e) {
      notify.error(e)
    } finally {
      loading.value = false
    }
  },
)
</script>
