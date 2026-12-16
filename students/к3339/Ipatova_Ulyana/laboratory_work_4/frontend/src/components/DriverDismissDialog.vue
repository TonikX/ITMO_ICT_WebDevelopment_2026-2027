<script setup>
import { ref } from 'vue'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { useNotificationStore } from '../stores/notification.js'
import { fullName } from '../utils/driverDisplay.js'

const props = defineProps({
  driver: { type: Object, required: true },
})
const emit = defineEmits(['close', 'saved'])
const notification = useNotificationStore()
const open = ref(true)
const dismissalDate = ref(props.driver.dismissal_date ?? '')
const dateErrors = ref([])
const errorMessage = ref('')
const submitting = ref(false)

async function dismissDriver() {
  if (submitting.value) {
    return
  }
  dateErrors.value = []
  errorMessage.value = ''

  if (!dismissalDate.value) {
    dateErrors.value = ['Укажите дату увольнения.']
    return
  }

  submitting.value = true
  try {
    await apiClient.patch(`/api/drivers/${props.driver.driver_id}/`, {
      dismissal_date: dismissalDate.value,
    })
    notification.showSuccess('Дата увольнения сохранена.')
    open.value = false
    emit('saved')
  } catch (error) {
    const formError = readFormErrors(error, { dismissal_date: 'Проверьте дату увольнения.' })
    dateErrors.value = formError.fields.dismissal_date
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
    aria-labelledby="driver-dismiss-title"
    @after-leave="emit('close')"
  >
    <v-card color="surface" class="pa-6">
      <h2 id="driver-dismiss-title" class="text-h6 mb-3">Оформить увольнение</h2>
      <p class="mb-1"><strong>{{ fullName(driver) }}</strong></p>
      <p class="mb-4">Дата увольнения считается последним рабочим днём. Карточка водителя сохранится в реестре.</p>
      <v-form novalidate :disabled="submitting" @submit.prevent="dismissDriver">
        <v-text-field
          v-model="dismissalDate"
          name="dismissal_date"
          label="Дата увольнения"
          type="date"
          persistent-placeholder
          required
          :error-messages="dateErrors"
        />
        <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4">{{ errorMessage }}</v-alert>
        <div class="d-flex justify-end flex-wrap ga-2">
          <v-btn variant="text" :disabled="submitting" @click="open = false">Отмена</v-btn>
          <v-btn type="submit" color="error" :loading="submitting" :disabled="submitting">
            Подтвердить увольнение
          </v-btn>
        </div>
      </v-form>
    </v-card>
  </v-dialog>
</template>
