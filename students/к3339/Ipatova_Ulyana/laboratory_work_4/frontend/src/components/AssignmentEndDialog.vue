<script setup>
import { ref } from 'vue'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { useNotificationStore } from '../stores/notification.js'

const props = defineProps({
  row: { type: Object, required: true },
})
const emit = defineEmits(['close', 'saved'])
const notification = useNotificationStore()
const open = ref(true)
const endDate = ref(props.row.assignment.end_date ?? '')
const dateErrors = ref([])
const errorMessage = ref('')
const submitting = ref(false)

async function endAssignment() {
  if (submitting.value) {
    return
  }
  dateErrors.value = []
  errorMessage.value = ''

  if (!endDate.value) {
    dateErrors.value = ['Укажите дату окончания.']
    return
  }

  submitting.value = true
  try {
    const id = props.row.assignment.assignment_id
    const response = await apiClient.patch(`/api/assignments/${id}/`, { end_date: endDate.value })
    notification.showSuccess('Дата окончания закрепления сохранена.')
    open.value = false
    emit('saved', response.data)
  } catch (error) {
    const formError = readFormErrors(error, { end_date: 'Проверьте дату окончания.' })
    dateErrors.value = formError.fields.end_date
    errorMessage.value = formError.message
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
    scrollable
    aria-labelledby="assignment-end-title"
    @after-leave="emit('close')"
  >
    <v-card color="surface">
      <v-card-title id="assignment-end-title" class="px-6 pt-5 pb-3">Завершить закрепление</v-card-title>
      <v-card-text class="px-6">
        <p class="mb-1"><strong>Водитель:</strong> {{ row.driverName }}</p>
        <p class="mb-1"><strong>Автобус:</strong> {{ row.busName }}</p>
        <p class="mb-1 text-break"><strong>Маршрут:</strong> {{ row.routeName }}</p>
        <p class="mb-3"><strong>Начало:</strong> {{ row.startDate }}</p>
        <p class="mb-4">Дата окончания входит в период закрепления.</p>

        <v-form id="assignment-end-form" novalidate :disabled="submitting" @submit.prevent="endAssignment">
          <v-text-field
            v-model="endDate"
            name="end_date"
            label="Дата окончания"
            type="date"
            persistent-placeholder
            required
            :error-messages="dateErrors"
          />
          <v-alert v-if="errorMessage" type="error" variant="tonal">{{ errorMessage }}</v-alert>
        </v-form>
      </v-card-text>
      <v-card-actions class="justify-end flex-wrap px-6 pb-4">
        <v-btn variant="text" :disabled="submitting" @click="open = false">Отмена</v-btn>
        <v-btn
          type="submit"
          form="assignment-end-form"
          color="error"
          :loading="submitting"
          :disabled="submitting"
        >
          Завершить
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
