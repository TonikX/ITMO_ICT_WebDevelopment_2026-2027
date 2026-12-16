<script setup>
import { computed, ref } from 'vue'
import { VSwitch } from 'vuetify/components'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { useNotificationStore } from '../stores/notification.js'

const props = defineProps({
  route: { type: Object, default: null },
})
const emit = defineEmits(['close', 'saved'])
const notification = useNotificationStore()
const open = ref(true)
const submitting = ref(false)
const errors = ref({})
const errorMessage = ref('')
const form = ref({
  route_number: props.route?.route_number ?? '',
  start_point: props.route?.start_point ?? '',
  end_point: props.route?.end_point ?? '',
  service_start_time: props.route?.service_start_time.slice(0, 5) ?? '',
  service_end_time: props.route?.service_end_time.slice(0, 5) ?? '',
  interval_minutes: props.route?.interval_minutes ?? '',
  duration_minutes: props.route?.duration_minutes ?? '',
  is_active: true,
})

const positiveNumberErrors = {
  route_number: 'Введите положительный целый номер маршрута.',
  interval_minutes: 'Укажите интервал целым числом минут больше нуля.',
  duration_minutes: 'Укажите длительность целым числом минут больше нуля.',
}
const requiredTextErrors = {
  start_point: 'Введите начальный пункт.',
  end_point: 'Введите конечный пункт.',
  service_start_time: 'Укажите время начала движения.',
  service_end_time: 'Укажите время окончания движения.',
}
const title = computed(function getTitle() {
  if (props.route) {
    return 'Редактировать маршрут'
  }
  return 'Добавить маршрут'
})

function validateForm(data) {
  for (const field of Object.keys(positiveNumberErrors)) {
    if (!Number.isInteger(data[field]) || data[field] <= 0) {
      errors.value[field] = positiveNumberErrors[field]
    }
  }

  for (const field of Object.keys(requiredTextErrors)) {
    if (!data[field]) {
      errors.value[field] = requiredTextErrors[field]
    }
  }

  return Object.keys(errors.value).length === 0
}

async function saveRoute() {
  if (submitting.value) {
    return
  }
  errors.value = {}
  errorMessage.value = ''

  const data = {
    route_number: Number(form.value.route_number),
    start_point: form.value.start_point.trim(),
    end_point: form.value.end_point.trim(),
    service_start_time: form.value.service_start_time,
    service_end_time: form.value.service_end_time,
    interval_minutes: Number(form.value.interval_minutes),
    duration_minutes: Number(form.value.duration_minutes),
  }
  if (!validateForm(data)) {
    return
  }

  submitting.value = true
  try {
    let response
    if (props.route) {
      for (const field of ['service_start_time', 'service_end_time']) {
        if (data[field] === props.route[field].slice(0, 5)) {
          delete data[field]
        }
      }
      response = await apiClient.patch(`/api/routes/${props.route.route_id}/`, data)
      notification.showSuccess('Сведения о маршруте сохранены.')
    } else {
      data.is_active = form.value.is_active
      response = await apiClient.post('/api/routes/', data)
      notification.showSuccess('Маршрут добавлен.')
    }

    open.value = false
    emit('saved', response.data)
  } catch (error) {
    const formError = readFormErrors(error, {
      ...positiveNumberErrors,
      ...requiredTextErrors,
      route_number: 'Проверьте номер маршрута. Если он занят, укажите другой.',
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
    aria-labelledby="route-form-title"
    @after-leave="emit('close')"
  >
    <v-card color="surface">
      <v-card-title id="route-form-title" class="px-6 pt-5 pb-3">{{ title }}</v-card-title>
      <v-card-text class="px-6">
        <v-form id="route-form" novalidate :disabled="submitting" @submit.prevent="saveRoute">
          <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4">{{ errorMessage }}</v-alert>

          <div class="form-grid">
            <v-text-field
              v-model="form.route_number"
              name="route_number"
              label="Номер маршрута"
              type="number"
              min="1"
              step="1"
              required
              :error-messages="errors.route_number"
            />
            <VSwitch v-if="!route" v-model="form.is_active" name="is_active" label="Активен" color="primary" />
          </div>

          <div class="form-grid">
            <v-text-field
              v-model="form.start_point"
              name="start_point"
              label="Начальный пункт"
              maxlength="150"
              required
              :error-messages="errors.start_point"
            />
            <v-text-field
              v-model="form.end_point"
              name="end_point"
              label="Конечный пункт"
              maxlength="150"
              required
              :error-messages="errors.end_point"
            />
            <v-text-field
              v-model="form.service_start_time"
              name="service_start_time"
              label="Начало движения"
              type="time"
              persistent-placeholder
              required
              :error-messages="errors.service_start_time"
            />
            <v-text-field
              v-model="form.service_end_time"
              name="service_end_time"
              label="Конец движения"
              type="time"
              persistent-placeholder
              required
              :error-messages="errors.service_end_time"
            />
            <v-text-field
              v-model="form.interval_minutes"
              name="interval_minutes"
              label="Интервал движения, мин"
              type="number"
              min="1"
              step="1"
              required
              :error-messages="errors.interval_minutes"
            />
            <v-text-field
              v-model="form.duration_minutes"
              name="duration_minutes"
              label="Длительность движения, мин"
              type="number"
              min="1"
              step="1"
              required
              :error-messages="errors.duration_minutes"
            />
          </div>
        </v-form>
      </v-card-text>
      <v-card-actions class="justify-end flex-wrap px-6 pb-4">
        <v-btn variant="text" :disabled="submitting" @click="open = false">Отмена</v-btn>
        <v-btn type="submit" form="route-form" color="primary" :loading="submitting" :disabled="submitting">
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
