<script setup>
import { computed, ref } from 'vue'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { useNotificationStore } from '../stores/notification.js'

const props = defineProps({
  assignment: { type: Object, default: null },
  drivers: { type: Array, required: true },
  buses: { type: Array, required: true },
  routes: { type: Array, required: true },
})
const emit = defineEmits(['close', 'saved'])
const notification = useNotificationStore()
const open = ref(true)
const submitting = ref(false)
const errors = ref({})
const errorMessage = ref('')
const form = ref({
  driver: props.assignment?.driver ?? null,
  bus: props.assignment?.bus ?? null,
  route: props.assignment?.route ?? null,
  start_date: props.assignment?.start_date ?? '',
  end_date: props.assignment?.end_date ?? '',
})

const requiredFields = {
  driver: 'Выберите водителя.',
  bus: 'Выберите автобус.',
  route: 'Выберите маршрут.',
  start_date: 'Укажите дату начала.',
}

const title = computed(function getTitle() {
  if (props.assignment) {
    return 'Редактировать закрепление'
  }
  return 'Добавить закрепление'
})

async function saveAssignment() {
  if (submitting.value) {
    return
  }
  errors.value = {}
  errorMessage.value = ''

  for (const field of Object.keys(requiredFields)) {
    if (!form.value[field]) {
      errors.value[field] = requiredFields[field]
    }
  }
  if (Object.keys(errors.value).length > 0) {
    return
  }

  const data = {
    driver: form.value.driver,
    bus: form.value.bus,
    route: form.value.route,
    start_date: form.value.start_date,
    end_date: form.value.end_date || null,
  }

  submitting.value = true
  try {
    let response
    if (props.assignment) {
      response = await apiClient.patch(`/api/assignments/${props.assignment.assignment_id}/`, data)
      notification.showSuccess('Закрепление обновлено.')
    } else {
      response = await apiClient.post('/api/assignments/', data)
      notification.showSuccess('Закрепление добавлено.')
    }

    open.value = false
    emit('saved', response.data)
  } catch (error) {
    const formError = readFormErrors(error, {
      ...requiredFields,
      end_date: 'Проверьте дату окончания.',
    })
    errors.value = formError.fields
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
    aria-labelledby="assignment-form-title"
    @after-leave="emit('close')"
  >
    <v-card color="surface">
      <v-card-title id="assignment-form-title" class="px-6 pt-5 pb-3">{{ title }}</v-card-title>
      <v-card-text class="px-6">
        <v-form id="assignment-form" novalidate :disabled="submitting" @submit.prevent="saveAssignment">
          <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4">{{ errorMessage }}</v-alert>
          <v-select
            v-model="form.driver"
            :items="drivers"
            name="driver"
            label="Водитель"
            required
            :error-messages="errors.driver"
          />
          <v-select
            v-model="form.bus"
            :items="buses"
            name="bus"
            label="Автобус"
            required
            :error-messages="errors.bus"
          />
          <v-select
            v-model="form.route"
            :items="routes"
            name="route"
            label="Маршрут"
            required
            :error-messages="errors.route"
          />
          <v-text-field
            v-model="form.start_date"
            name="start_date"
            label="Дата начала"
            type="date"
            persistent-placeholder
            required
            :error-messages="errors.start_date"
          />
          <v-text-field
            v-model="form.end_date"
            name="end_date"
            label="Дата окончания (необязательно)"
            type="date"
            persistent-placeholder
            :error-messages="errors.end_date"
          />
        </v-form>
      </v-card-text>
      <v-card-actions class="justify-end flex-wrap px-6 pb-4">
        <v-btn variant="text" :disabled="submitting" @click="open = false">Отмена</v-btn>
        <v-btn type="submit" form="assignment-form" color="primary" :loading="submitting" :disabled="submitting">
          Сохранить
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
