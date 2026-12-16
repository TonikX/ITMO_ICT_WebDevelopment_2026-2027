<script setup>
import { ref } from 'vue'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { useNotificationStore } from '../stores/notification.js'

const props = defineProps({
  route: { type: Object, required: true },
})
const emit = defineEmits(['close', 'saved'])
const notification = useNotificationStore()
const open = ref(true)
const submitting = ref(false)
const errorMessage = ref('')
const newStatus = !props.route.is_active
const actionTitle = newStatus ? 'Открыть маршрут' : 'Закрыть маршрут'
const fallbackMessage = newStatus ? 'Не удалось открыть маршрут.' : 'Не удалось закрыть маршрут.'

async function saveStatus() {
  if (submitting.value) {
    return
  }
  errorMessage.value = ''
  submitting.value = true

  try {
    const response = await apiClient.patch(`/api/routes/${props.route.route_id}/`, { is_active: newStatus })
    notification.showSuccess(newStatus ? 'Маршрут открыт.' : 'Маршрут закрыт.')
    open.value = false
    emit('saved', response.data)
  } catch (error) {
    const formError = readFormErrors(error, { is_active: fallbackMessage }, fallbackMessage)
    errorMessage.value = formError.fields.is_active?.join(' ') || formError.message
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <v-dialog
    v-model="open"
    :persistent="submitting"
    max-width="480"
    aria-labelledby="route-status-title"
    @after-leave="emit('close')"
  >
    <v-card color="surface" class="pa-6">
      <h2 id="route-status-title" class="text-h6 mb-3">{{ actionTitle }}</h2>
      <p class="mb-1"><strong>Маршрут №{{ route.route_number }}</strong></p>
      <p class="mb-4">Новый статус: {{ newStatus ? 'Активен' : 'Неактивен' }}</p>

      <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4">{{ errorMessage }}</v-alert>
      <div class="d-flex justify-end flex-wrap ga-2">
        <v-btn variant="text" :disabled="submitting" @click="open = false">Отмена</v-btn>
        <v-btn
          :color="newStatus ? 'primary' : 'error'"
          :loading="submitting"
          :disabled="submitting"
          @click="saveStatus"
        >
          {{ actionTitle }}
        </v-btn>
      </div>
    </v-card>
  </v-dialog>
</template>
