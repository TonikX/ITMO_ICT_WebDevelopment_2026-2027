<script setup>
import { computed, ref } from 'vue'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { useNotificationStore } from '../stores/notification.js'
import { findBusType } from '../utils/busDisplay.js'

const props = defineProps({
  bus: { type: Object, default: null },
  types: { type: Array, required: true },
})
const emit = defineEmits(['close', 'saved'])
const notification = useNotificationStore()
const open = ref(true)
const submitting = ref(false)
const errors = ref({})
const errorMessage = ref('')
const form = ref({
  registration_number: props.bus?.registration_number ?? '',
  bus_type: props.bus?.bus_type ?? null,
  arrival_date: props.bus?.arrival_date ?? '',
})

const title = computed(function getTitle() {
  if (props.bus) {
    return 'Редактировать автобус'
  }
  return 'Добавить автобус'
})

const selectedType = computed(function getSelectedType() {
  return findBusType(props.types, form.value.bus_type)
})

async function saveBus() {
  if (submitting.value) {
    return
  }
  errors.value = {}
  errorMessage.value = ''

  const data = {
    registration_number: form.value.registration_number.trim(),
    bus_type: form.value.bus_type,
    arrival_date: form.value.arrival_date,
  }
  if (!data.registration_number) {
    errors.value.registration_number = 'Введите государственный регистрационный номер.'
  }
  if (!selectedType.value) {
    errors.value.bus_type = 'Выберите тип автобуса.'
  }
  if (!data.arrival_date) {
    errors.value.arrival_date = 'Укажите дату поступления.'
  }
  if (Object.keys(errors.value).length > 0) {
    return
  }

  submitting.value = true
  try {
    if (props.bus) {
      await apiClient.patch(`/api/buses/${props.bus.bus_id}/`, data)
      notification.showSuccess('Сведения об автобусе сохранены.')
    } else {
      await apiClient.post('/api/buses/', data)
      notification.showSuccess('Автобус добавлен.')
    }

    open.value = false
    emit('saved')
  } catch (error) {
    const formError = readFormErrors(error, {
      registration_number: 'Проверьте госномер. Если он занят, укажите другой.',
      bus_type: 'Проверьте тип автобуса.',
      arrival_date: 'Проверьте дату поступления.',
      write_off_date: 'Дата поступления не может быть позже даты списания.',
    })
    errors.value = formError.fields
    errorMessage.value = formError.message
    // При изменении даты поступления сервер может указать на уже сохранённую дату списания.
    if (errors.value.write_off_date) {
      errors.value.arrival_date = errors.value.write_off_date
    }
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
    aria-labelledby="bus-form-title"
    @after-leave="emit('close')"
  >
    <v-card color="surface">
      <v-card-title id="bus-form-title" class="px-6 pt-5 pb-3">{{ title }}</v-card-title>
      <v-card-text class="px-6">
        <v-form id="bus-form" novalidate :disabled="submitting" @submit.prevent="saveBus">
          <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4">{{ errorMessage }}</v-alert>
          <v-text-field
            v-model="form.registration_number"
            label="Государственный регистрационный номер"
            name="registration_number"
            maxlength="20"
            required
            :error-messages="errors.registration_number"
          />
          <v-select
            v-model="form.bus_type"
            :items="types"
            item-title="type_name"
            item-value="bus_type_id"
            label="Тип автобуса"
            name="bus_type"
            required
            :error-messages="errors.bus_type"
          />
          <p v-if="selectedType" class="mb-4 text-muted">Вместимость: {{ selectedType.capacity }} чел.</p>
          <v-text-field
            v-model="form.arrival_date"
            label="Дата поступления"
            name="arrival_date"
            type="date"
            persistent-placeholder
            required
            :error-messages="errors.arrival_date"
          />
        </v-form>
      </v-card-text>
      <v-card-actions class="justify-end flex-wrap px-6 pb-4">
        <v-btn variant="text" :disabled="submitting" @click="open = false">Отмена</v-btn>
        <v-btn
          type="submit"
          form="bus-form"
          variant="flat"
          color="primary"
          :loading="submitting"
          :disabled="submitting"
        >
          Сохранить изменения
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
