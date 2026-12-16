<script setup>
import { ref } from 'vue'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { useNotificationStore } from '../stores/notification.js'

const props = defineProps({
  bus: { type: Object, required: true },
})
const emit = defineEmits(['close', 'saved'])
const notification = useNotificationStore()
const open = ref(true)
const writeOffDate = ref(props.bus.write_off_date ?? '')
const dateErrors = ref([])
const errorMessage = ref('')
const submitting = ref(false)

async function writeOffBus() {
  if (submitting.value) {
    return
  }
  dateErrors.value = []
  errorMessage.value = ''

  if (!writeOffDate.value) {
    dateErrors.value = ['Укажите дату списания.']
    return
  }

  submitting.value = true
  try {
    await apiClient.patch(`/api/buses/${props.bus.bus_id}/`, {
      write_off_date: writeOffDate.value,
    })
    notification.showSuccess('Дата списания сохранена.')
    open.value = false
    emit('saved')
  } catch (error) {
    const formError = readFormErrors(error, { write_off_date: 'Проверьте дату списания.' })
    dateErrors.value = formError.fields.write_off_date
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
    aria-labelledby="bus-write-off-title"
    @after-leave="emit('close')"
  >
    <v-card color="surface" class="pa-6">
      <h2 id="bus-write-off-title" class="text-h6 mb-3">Оформить списание</h2>
      <p class="mb-1"><strong>{{ bus.registration_number }}</strong></p>
      <p class="mb-4">День списания входит в период эксплуатации. Запись автобуса сохранится в реестре.</p>
      <v-form novalidate :disabled="submitting" @submit.prevent="writeOffBus">
        <v-text-field
          v-model="writeOffDate"
          name="write_off_date"
          label="Дата списания"
          type="date"
          persistent-placeholder
          required
          :error-messages="dateErrors"
        />
        <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4">{{ errorMessage }}</v-alert>
        <div class="d-flex justify-end flex-wrap ga-2">
          <v-btn variant="text" :disabled="submitting" @click="open = false">Отмена</v-btn>
          <v-btn type="submit" color="error" :loading="submitting" :disabled="submitting">
            Подтвердить списание
          </v-btn>
        </div>
      </v-form>
    </v-card>
  </v-dialog>
</template>
