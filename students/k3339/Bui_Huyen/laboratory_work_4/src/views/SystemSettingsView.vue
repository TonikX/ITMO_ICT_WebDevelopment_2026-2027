<template>
  <div>
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-6">
      <div>
        <div class="text-overline text-primary font-weight-bold">АДМИНИСТРИРОВАНИЕ</div>
        <h1 class="text-h4 font-weight-bold">Настройки системы</h1>
        <p class="text-body-2 text-medium-emphasis mt-1">Основная информация и региональные параметры ZooCare.</p>
      </div>
      <v-btn variant="outlined" prepend-icon="mdi-refresh" :loading="loading" @click="loadSettings">Обновить</v-btn>
    </div>

    <v-alert v-if="loadError" type="error" variant="tonal" class="mb-4" closable>{{ loadError }}</v-alert>

    <v-form ref="formRef" v-model="formValid" @submit.prevent="saveSettings">
      <v-row>
        <v-col cols="12" lg="7">
          <v-card rounded="lg" elevation="1">
            <v-card-title class="d-flex align-center ga-2 pt-5"><v-icon color="primary">mdi-domain</v-icon>Информация о зоопарке</v-card-title>
            <v-card-text class="pt-4">
              <v-text-field v-model="form.zoo_name" label="Название зоопарка" :rules="[requiredRule]" maxlength="150" counter="150" />
              <v-textarea v-model="form.zoo_address" label="Адрес" rows="2" auto-grow maxlength="500" />
              <v-row>
                <v-col cols="12" md="6"><v-text-field v-model="form.contact_email" label="Контактный email" type="email" :rules="[emailRule]" /></v-col>
                <v-col cols="12" md="6"><v-text-field v-model="form.contact_phone" label="Контактный телефон" /></v-col>
              </v-row>
            </v-card-text>
          </v-card>
        </v-col>
        <v-col cols="12" lg="5">
          <v-card rounded="lg" elevation="1">
            <v-card-title class="d-flex align-center ga-2 pt-5"><v-icon color="primary">mdi-earth</v-icon>Общие настройки</v-card-title>
            <v-card-text class="pt-4">
              <v-select v-model="form.timezone" label="Часовой пояс" :items="timezoneOptions" />
              <div class="text-caption text-medium-emphasis mt-n4 mb-3">Для регионов с переходом на летнее время смещение UTC меняется автоматически.</div>
              <v-select v-model="form.date_format" label="Формат даты" :items="dateFormatOptions" />
              <v-select v-model="form.currency" label="Валюта" :items="currencyOptions" />
              <v-alert type="info" variant="tonal" density="compact" class="mt-2">Параметры сохраняются в базе данных. Их применение ко всем страницам и расчётам времени можно подключить отдельно.</v-alert>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
      <div class="d-flex flex-wrap align-center justify-end ga-3 mt-5">
        <div v-if="updatedAt" class="text-caption text-medium-emphasis mr-auto">Последнее обновление: {{ formatUpdatedAt(updatedAt) }}</div>
        <v-btn variant="text" :disabled="loading || saving" @click="resetForm">Сбросить изменения</v-btn>
        <v-btn color="primary" type="submit" prepend-icon="mdi-content-save" :loading="saving" :disabled="loading || !formValid">Сохранить настройки</v-btn>
      </div>
    </v-form>

    <v-snackbar v-model="snackbar" :color="snackbarColor" timeout="3500">{{ snackbarText }}</v-snackbar>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { getApiError } from '@/api/http'
import { systemSettingsApi, type SystemSettings, type SystemSettingsPayload } from '@/api/systemSettings'

const formRef = ref()
const formValid = ref(false)
const loading = ref(false)
const saving = ref(false)
const loadError = ref('')
const snackbar = ref(false)
const snackbarText = ref('')
const snackbarColor = ref<'success' | 'error'>('success')
const updatedAt = ref<string | null>(null)
const defaults: SystemSettingsPayload = {
  zoo_name: '', zoo_address: '', contact_email: '', contact_phone: '',
  timezone: 'Europe/Moscow', date_format: 'DD.MM.YYYY', currency: 'RUB',
}
const form = reactive<SystemSettingsPayload>({ ...defaults })
let saved: SystemSettingsPayload = { ...defaults }

const timezoneOptions = [
  { title: 'UTC−08:00 — Лос-Анджелес (зимой)', value: 'America/Los_Angeles' },
  { title: 'UTC−07:00 — Денвер (зимой)', value: 'America/Denver' },
  { title: 'UTC−06:00 — Чикаго (зимой)', value: 'America/Chicago' },
  { title: 'UTC−05:00 — Нью-Йорк (зимой)', value: 'America/New_York' },
  { title: 'UTC+00:00 — Лондон (зимой)', value: 'Europe/London' },
  { title: 'UTC+00:00 — Всемирное координированное время', value: 'UTC' },
  { title: 'UTC+01:00 — Берлин (зимой)', value: 'Europe/Berlin' },
  { title: 'UTC+03:00 — Москва', value: 'Europe/Moscow' },
  { title: 'UTC+04:00 — Дубай', value: 'Asia/Dubai' },
  { title: 'UTC+05:30 — Нью-Дели', value: 'Asia/Kolkata' },
  { title: 'UTC+07:00 — Бангкок', value: 'Asia/Bangkok' },
  { title: 'UTC+07:00 — Хошимин', value: 'Asia/Ho_Chi_Minh' },
  { title: 'UTC+08:00 — Шанхай', value: 'Asia/Shanghai' },
  { title: 'UTC+09:00 — Токио', value: 'Asia/Tokyo' },
  { title: 'UTC+10:00 — Сидней (зимой)', value: 'Australia/Sydney' },
]
const dateFormatOptions = ['DD.MM.YYYY', 'YYYY-MM-DD', 'MM/DD/YYYY']
const currencyOptions = ['RUB', 'USD', 'EUR']
const requiredRule = (value: string) => Boolean(value?.trim()) || 'Обязательное поле.'
const emailRule = (value: string) => !value || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value) || 'Введите корректный email.'

function applySettings(data: SystemSettings) {
  Object.assign(form, {
    zoo_name: data.zoo_name,
    zoo_address: data.zoo_address,
    contact_email: data.contact_email,
    contact_phone: data.contact_phone,
    timezone: data.timezone,
    date_format: data.date_format,
    currency: data.currency,
  })
  saved = { ...form }
  updatedAt.value = data.updated_at
}

async function loadSettings() {
  loading.value = true
  loadError.value = ''
  try {
    applySettings(await systemSettingsApi.get())
  } catch (error) {
    loadError.value = getApiError(error)
  } finally {
    loading.value = false
  }
}

async function saveSettings() {
  const result = await formRef.value?.validate()
  if (!result?.valid) return
  saving.value = true
  try {
    applySettings(await systemSettingsApi.update({ ...form }))
    snackbarColor.value = 'success'
    snackbarText.value = 'Настройки успешно сохранены.'
    snackbar.value = true
  } catch (error) {
    snackbarColor.value = 'error'
    snackbarText.value = getApiError(error)
    snackbar.value = true
  } finally {
    saving.value = false
  }
}

function resetForm() { Object.assign(form, saved) }
function formatUpdatedAt(value: string) { return new Date(value).toLocaleString() }
onMounted(loadSettings)
</script>
