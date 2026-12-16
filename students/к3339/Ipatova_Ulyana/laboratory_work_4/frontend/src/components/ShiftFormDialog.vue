<script setup>
import { computed, ref } from 'vue'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { useNotificationStore } from '../stores/notification.js'
import { moscowInputTime, moscowTimeForApi, shiftReasons, shiftStatuses } from '../utils/shiftDisplay.js'

const props = defineProps({
  shift: { type: Object, default: null },
  action: { type: String, required: true },
  assignments: { type: Array, required: true },
  drivers: { type: Array, required: true },
  buses: { type: Array, required: true },
})
const emit = defineEmits(['close', 'saved'])
const notification = useNotificationStore()
const open = ref(true)
const submitting = ref(false)
const errors = ref({})
const errorMessage = ref('')
const form = ref({
  assignment: props.shift?.assignment ?? null,
  planned_start_at: props.shift ? moscowInputTime(props.shift.planned_start_at) : '',
  planned_end_at: props.shift ? moscowInputTime(props.shift.planned_end_at) : '',
  status: props.shift?.status ?? 'planned',
  actual_driver: props.shift?.actual_driver ?? null,
  actual_bus: props.shift?.actual_bus ?? null,
  deviation_reason: props.shift?.deviation_reason ?? '',
})

const requiredFields = {
  assignment: 'Выберите назначение.',
  planned_start_at: 'Укажите дату и время начала.',
  planned_end_at: 'Укажите дату и время окончания.',
}

const title = computed(function getTitle() {
  if (props.shift) {
    return 'Редактировать смену'
  }
  return 'Добавить смену'
})

function fillActualParticipants() {
  const assignment = props.assignments.find(item => item.value === form.value.assignment)
  if (!assignment) {
    return
  }
  if (form.value.actual_driver === null) {
    form.value.actual_driver = assignment.driver
  }
  if (form.value.actual_bus === null) {
    form.value.actual_bus = assignment.bus
  }
}

function changeAssignment(assignmentId) {
  form.value.assignment = assignmentId
  if (form.value.status === 'completed') {
    fillActualParticipants()
  }
}

function changeStatus(status) {
  form.value.status = status
  if (status === 'cancelled') {
    form.value.actual_driver = null
    form.value.actual_bus = null
  } else if (status === 'completed') {
    fillActualParticipants()
  }
}

if (props.action === 'replacement') {
  changeStatus('completed')
}

function focusField() {
  let field = 'shift-assignment'
  if (props.action === 'status') {
    field = 'shift-status'
  } else if (props.action === 'replacement') {
    field = 'shift-actual-driver'
  }
  document.getElementById(field)?.focus()
}

async function saveShift() {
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

  const data = { ...form.value }
  for (const field of ['planned_start_at', 'planned_end_at']) {
    // При изменении других полей оставляем исходное время с его точностью.
    if (props.shift && data[field] === moscowInputTime(props.shift[field])) {
      delete data[field]
    } else {
      data[field] = moscowTimeForApi(data[field])
    }
  }

  submitting.value = true
  try {
    let response
    if (props.shift) {
      response = await apiClient.patch(`/api/shifts/${props.shift.shift_id}/`, data)
      notification.showSuccess('Смена обновлена.')
    } else {
      response = await apiClient.post('/api/shifts/', data)
      notification.showSuccess('Смена добавлена.')
    }
    open.value = false
    emit('saved', response.data)
  } catch (error) {
    const formError = readFormErrors(error, {
      ...requiredFields,
      status: 'Проверьте статус смены.',
      actual_driver: 'Проверьте фактического водителя.',
      actual_bus: 'Проверьте фактический автобус.',
      deviation_reason: 'Проверьте причину отклонения.',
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
    max-width="760"
    scrollable
    aria-labelledby="shift-form-title"
    @after-enter="focusField"
    @after-leave="emit('close')"
  >
    <v-card color="surface">
      <v-card-title id="shift-form-title" class="px-6 pt-5 pb-3">{{ title }}</v-card-title>
      <v-card-text class="px-6">
        <v-form id="shift-form" novalidate :disabled="submitting" @submit.prevent="saveShift">
          <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4">{{ errorMessage }}</v-alert>
          <v-select
            id="shift-assignment"
            :model-value="form.assignment"
            :items="assignments"
            name="assignment"
            label="Назначение"
            required
            :error-messages="errors.assignment"
            @update:model-value="changeAssignment"
          />
          <div class="form-grid">
            <v-text-field
              v-model="form.planned_start_at"
              name="planned_start_at"
              label="Начало смены (по Москве)"
              type="datetime-local"
              persistent-placeholder
              required
              :error-messages="errors.planned_start_at"
            />
            <v-text-field
              v-model="form.planned_end_at"
              name="planned_end_at"
              label="Окончание смены (по Москве)"
              type="datetime-local"
              persistent-placeholder
              required
              :error-messages="errors.planned_end_at"
            />
          </div>
          <v-select
            id="shift-status"
            :model-value="form.status"
            :items="shiftStatuses"
            name="status"
            label="Статус"
            required
            :error-messages="errors.status"
            @update:model-value="changeStatus"
          />
          <div class="form-grid">
            <v-select
              id="shift-actual-driver"
              v-model="form.actual_driver"
              :items="drivers"
              name="actual_driver"
              label="Фактический водитель"
              :required="form.status === 'completed'"
              :disabled="form.status === 'cancelled'"
              :error-messages="errors.actual_driver"
              clearable
            />
            <v-select
              v-model="form.actual_bus"
              :items="buses"
              name="actual_bus"
              label="Фактический автобус"
              :required="form.status === 'completed'"
              :disabled="form.status === 'cancelled'"
              :error-messages="errors.actual_bus"
              clearable
            />
          </div>
          <v-select
            v-model="form.deviation_reason"
            :items="shiftReasons"
            name="deviation_reason"
            label="Причина отклонения"
            :required="form.status === 'cancelled'"
            :error-messages="errors.deviation_reason"
          />
        </v-form>
      </v-card-text>
      <v-card-actions class="justify-end flex-wrap px-6 pb-4">
        <v-btn variant="text" :disabled="submitting" @click="open = false">Отмена</v-btn>
        <v-btn type="submit" form="shift-form" color="primary" :loading="submitting" :disabled="submitting">
          Сохранить
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<style scoped>
.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  column-gap: 16px;
}

@media (max-width: 599px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>
