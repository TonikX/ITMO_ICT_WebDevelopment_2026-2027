<script setup>
import { computed, onMounted, ref } from 'vue'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { useNotificationStore } from '../stores/notification.js'

const props = defineProps({
  driver: { type: Object, default: null },
  classes: { type: Array, required: true },
})
const emit = defineEmits(['close', 'saved'])
const notification = useNotificationStore()
const open = ref(true)
const loading = ref(Boolean(props.driver))
const loadError = ref('')
const submitting = ref(false)
const errors = ref({})
const errorMessage = ref('')
const savedPassport = ref(null)
const passportSavedHere = ref(false)
const form = ref({
  last_name: props.driver?.last_name ?? '',
  first_name: props.driver?.first_name ?? '',
  middle_name: props.driver?.middle_name ?? '',
  birth_date: props.driver?.birth_date ?? '',
  driver_class: props.driver?.driver_class ?? null,
  employment_date: props.driver?.employment_date ?? '',
  experience_months_before_employment: props.driver?.experience_months_before_employment ?? 0,
  passport_series: '',
  passport_number: '',
  passport_issue_date: '',
  passport_issued_by: '',
})

const driverErrors = {
  last_name: 'Проверьте фамилию.',
  first_name: 'Проверьте имя.',
  middle_name: 'Проверьте отчество.',
  birth_date: 'Проверьте дату рождения.',
  driver_class: 'Выберите класс водителя.',
  employment_date: 'Проверьте дату трудоустройства.',
  experience_months_before_employment: 'Укажите стаж в целых месяцах.',
}

const passportErrors = {
  passport_series: 'Проверьте серию паспорта.',
  passport_number: 'Проверьте номер паспорта.',
  passport_issue_date: 'Проверьте дату выдачи паспорта.',
  passport_issued_by: 'Проверьте, кем выдан паспорт.',
}

const title = computed(function getTitle() {
  if (props.driver) {
    return 'Редактировать водителя'
  }
  return 'Добавить водителя'
})

const hasFormError = computed(function checkFormError() {
  return Boolean(errorMessage.value) || Object.keys(errors.value).length > 0
})

async function loadPassport() {
  if (!props.driver) {
    return
  }
  loading.value = true
  loadError.value = ''

  try {
    const response = await apiClient.get(`/api/passports/${props.driver.passport}/`)
    savedPassport.value = response.data
    for (const field of Object.keys(passportErrors)) {
      form.value[field] = savedPassport.value[field]
    }
  } catch (error) {
    loadError.value = error.userMessage
  } finally {
    loading.value = false
  }
}

function validateForm(data, passportData) {
  const requiredFields = {
    last_name: 'Введите фамилию.',
    first_name: 'Введите имя.',
    birth_date: 'Укажите дату рождения.',
    driver_class: 'Выберите класс водителя.',
    employment_date: 'Укажите дату трудоустройства.',
    passport_series: 'Введите серию паспорта.',
    passport_number: 'Введите номер паспорта.',
    passport_issue_date: 'Укажите дату выдачи паспорта.',
    passport_issued_by: 'Укажите, кем выдан паспорт.',
  }
  const fields = { ...data, ...passportData }

  for (const field of Object.keys(requiredFields)) {
    if (!fields[field]) {
      errors.value[field] = requiredFields[field]
    }
  }
  if (!Number.isInteger(data.experience_months_before_employment) || data.experience_months_before_employment < 0) {
    errors.value.experience_months_before_employment = 'Укажите целое число месяцев от 0.'
  }
  return Object.keys(errors.value).length === 0
}

function changedFields(data, saved) {
  const changes = {}
  for (const field of Object.keys(data)) {
    if (data[field] !== saved[field]) {
      changes[field] = data[field]
    }
  }
  return changes
}

function showFormError(error, fields) {
  const formError = readFormErrors(error, fields)
  errors.value = formError.fields
  errorMessage.value = formError.message
}

async function savePassport(data) {
  if (!savedPassport.value) {
    const response = await apiClient.post('/api/passports/', data)
    savedPassport.value = response.data
    passportSavedHere.value = true
    return
  }

  const changes = changedFields(data, savedPassport.value)
  if (Object.keys(changes).length > 0) {
    const response = await apiClient.patch(`/api/passports/${savedPassport.value.passport_id}/`, changes)
    savedPassport.value = response.data
    passportSavedHere.value = true
  }
}

async function saveDriver() {
  if (submitting.value) {
    return
  }
  errors.value = {}
  errorMessage.value = ''

  const data = {
    last_name: form.value.last_name.trim(),
    first_name: form.value.first_name.trim(),
    middle_name: form.value.middle_name.trim(),
    birth_date: form.value.birth_date,
    employment_date: form.value.employment_date,
    driver_class: form.value.driver_class,
    experience_months_before_employment: Number(form.value.experience_months_before_employment),
  }
  const passportData = {
    passport_series: form.value.passport_series.trim(),
    passport_number: form.value.passport_number.trim(),
    passport_issue_date: form.value.passport_issue_date,
    passport_issued_by: form.value.passport_issued_by.trim(),
  }
  if (!validateForm(data, passportData)) {
    return
  }

  submitting.value = true
  try {
    try {
      await savePassport(passportData)
    } catch (error) {
      showFormError(error, passportErrors)
      return
    }

    if (props.driver) {
      const changes = changedFields(data, props.driver)
      if (Object.keys(changes).length > 0) {
        await apiClient.patch(`/api/drivers/${props.driver.driver_id}/`, changes)
      }
      if (Object.keys(changes).length > 0 || passportSavedHere.value) {
        notification.showSuccess('Сведения о водителе сохранены.')
      }
    } else {
      data.passport = savedPassport.value.passport_id
      await apiClient.post('/api/drivers/', data)
      notification.showSuccess('Водитель добавлен.')
    }

    open.value = false
    emit('saved')
  } catch (error) {
    showFormError(error, { ...driverErrors, passport: 'Не удалось привязать паспорт к водителю.' })
    if (errors.value.passport) {
      errorMessage.value = errors.value.passport.join(' ')
    }
  } finally {
    submitting.value = false
  }
}

onMounted(loadPassport)
</script>

<template>
  <v-dialog
    v-model="open"
    :persistent="submitting"
    max-width="760"
    scrollable
    aria-labelledby="driver-form-title"
    @after-leave="emit('close')"
  >
    <v-card color="surface">
      <v-card-title id="driver-form-title" class="px-6 pt-5 pb-3">{{ title }}</v-card-title>
      <v-card-text class="px-6">
        <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка паспорта" />
        <v-alert v-else-if="loadError" type="error" variant="tonal">
          {{ loadError }}
          <div class="mt-2">
            <v-btn variant="text" @click="loadPassport">Повторить</v-btn>
          </div>
        </v-alert>
        <v-form v-else id="driver-form" novalidate :disabled="submitting" @submit.prevent="saveDriver">
          <v-alert v-if="passportSavedHere && hasFormError" color="highlight" class="mb-4">
            Паспорт уже сохранён. Исправьте ошибки и повторите сохранение водителя.
          </v-alert>
          <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4">{{ errorMessage }}</v-alert>

          <h2 class="text-subtitle-1 font-weight-bold mb-3">Персональные данные</h2>
          <div class="form-grid">
            <v-text-field v-model="form.last_name" label="Фамилия" name="last_name" maxlength="100" required :error-messages="errors.last_name" />
            <v-text-field v-model="form.first_name" label="Имя" name="first_name" maxlength="100" required :error-messages="errors.first_name" />
            <v-text-field v-model="form.middle_name" label="Отчество (необязательно)" name="middle_name" maxlength="100" :error-messages="errors.middle_name" />
            <v-text-field v-model="form.birth_date" label="Дата рождения" name="birth_date" type="date" persistent-placeholder required :error-messages="errors.birth_date" />
          </div>

          <h2 class="text-subtitle-1 font-weight-bold mb-3">Трудовые сведения</h2>
          <div class="form-grid">
            <v-select
              v-model="form.driver_class"
              :items="classes"
              item-title="class_name"
              item-value="class_id"
              label="Класс водителя"
              name="driver_class"
              required
              :error-messages="errors.driver_class"
            />
            <v-text-field v-model="form.employment_date" label="Дата трудоустройства" name="employment_date" type="date" persistent-placeholder required :error-messages="errors.employment_date" />
            <v-text-field v-model="form.experience_months_before_employment" label="Стаж до трудоустройства, мес." name="experience_months_before_employment" type="number" min="0" step="1" :error-messages="errors.experience_months_before_employment" />
          </div>

          <h2 class="text-subtitle-1 font-weight-bold mb-3">Паспортные данные</h2>
          <div class="form-grid">
            <v-text-field v-model="form.passport_series" label="Серия паспорта" name="passport_series" maxlength="10" required :error-messages="errors.passport_series" />
            <v-text-field v-model="form.passport_number" label="Номер паспорта" name="passport_number" maxlength="20" required :error-messages="errors.passport_number" />
            <v-text-field v-model="form.passport_issue_date" label="Дата выдачи паспорта" name="passport_issue_date" type="date" persistent-placeholder required :error-messages="errors.passport_issue_date" />
            <v-text-field v-model="form.passport_issued_by" label="Кем выдан паспорт" name="passport_issued_by" maxlength="255" required :error-messages="errors.passport_issued_by" />
          </div>
        </v-form>
      </v-card-text>
      <v-card-actions class="justify-end flex-wrap px-6 pb-4">
        <v-btn variant="text" :disabled="submitting" @click="open = false">Отмена</v-btn>
        <v-btn
          type="submit"
          form="driver-form"
          variant="flat"
          color="primary"
          :loading="submitting"
          :disabled="submitting || loading || !!loadError"
        >
          Сохранить изменения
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
