<script setup>
import { computed, onMounted, ref } from 'vue'
import apiClient from '../api/client.js'
import { displayDate, displaySalary, driverClassName, employmentStatus, fullName, todayInMoscow } from '../utils/driverDisplay.js'

const props = defineProps({
  driverId: { type: Number, required: true },
  classes: { type: Array, required: true },
})
const emit = defineEmits(['close'])
const open = ref(true)
const loading = ref(true)
const errorMessage = ref('')
const driver = ref(null)
const passport = ref(null)
const currentAssignment = ref(null)
const today = ref(todayInMoscow())

const status = computed(function getStatus() {
  return employmentStatus(driver.value, today.value)
})

async function loadDetails() {
  loading.value = true
  errorMessage.value = ''
  currentAssignment.value = null
  today.value = todayInMoscow()

  try {
    const driverResponse = await apiClient.get(`/api/drivers/${props.driverId}/`)
    driver.value = driverResponse.data

    const responses = await Promise.all([
      apiClient.get(`/api/passports/${driver.value.passport}/`),
      apiClient.get('/api/assignments/'),
    ])
    passport.value = responses[0].data

    // У водителя может быть только одно назначение с непересекающимся периодом на эту дату.
    for (const assignment of responses[1].data) {
      if (assignment.driver !== props.driverId || assignment.start_date > today.value) {
        continue
      }
      if (assignment.end_date && assignment.end_date < today.value) {
        continue
      }
      const related = await Promise.all([
        apiClient.get(`/api/buses/${assignment.bus}/`),
        apiClient.get(`/api/routes/${assignment.route}/`),
      ])
      currentAssignment.value = {
        startDate: assignment.start_date,
        endDate: assignment.end_date,
        bus: related[0].data,
        route: related[1].data,
      }
      break
    }
  } catch (error) {
    errorMessage.value = error.userMessage
  } finally {
    loading.value = false
  }
}

onMounted(loadDetails)
</script>

<template>
  <v-dialog v-model="open" max-width="720" scrollable aria-labelledby="driver-details-title" @after-leave="emit('close')">
    <v-card color="surface">
      <v-card-title id="driver-details-title" class="px-6 pt-5 pb-3">Сведения о водителе</v-card-title>
      <v-card-text class="px-6">
        <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка сведений" />
        <v-alert v-else-if="errorMessage" type="error" variant="tonal">
          {{ errorMessage }}
          <div class="mt-2">
            <v-btn variant="text" @click="loadDetails">Повторить</v-btn>
          </div>
        </v-alert>
        <div v-else-if="driver && passport" class="details-grid">
          <section>
            <h2 class="text-subtitle-1 font-weight-bold mb-2">Персональные данные</h2>
            <p><strong>ФИО:</strong> {{ fullName(driver) }}</p>
            <p><strong>Дата рождения:</strong> {{ displayDate(driver.birth_date) }}</p>
          </section>
          <section>
            <h2 class="text-subtitle-1 font-weight-bold mb-2">Паспортные данные</h2>
            <p><strong>Серия:</strong> {{ passport.passport_series }}</p>
            <p><strong>Номер:</strong> {{ passport.passport_number }}</p>
            <p><strong>Дата выдачи:</strong> {{ displayDate(passport.passport_issue_date) }}</p>
            <p><strong>Кем выдан:</strong> {{ passport.passport_issued_by }}</p>
          </section>
          <section>
            <h2 class="text-subtitle-1 font-weight-bold mb-2">Трудовые сведения</h2>
            <p><strong>Класс:</strong> {{ driverClassName(classes, driver.driver_class) }}</p>
            <p><strong>Дата трудоустройства:</strong> {{ displayDate(driver.employment_date) }}</p>
            <p><strong>Стаж до трудоустройства:</strong> {{ driver.experience_months_before_employment }} мес.</p>
            <p><strong>Общий стаж:</strong> {{ driver.total_experience_months }} мес.</p>
            <p><strong>Оклад:</strong> {{ displaySalary(driver.monthly_salary) }}</p>
            <p v-if="driver.dismissal_date"><strong>Дата увольнения:</strong> {{ displayDate(driver.dismissal_date) }}</p>
            <v-chip :color="status.color" size="small" variant="tonal">{{ status.label }}</v-chip>
          </section>
          <section>
            <h2 class="text-subtitle-1 font-weight-bold mb-2">Текущее закрепление</h2>
            <template v-if="currentAssignment">
              <p><strong>Автобус:</strong> {{ currentAssignment.bus.registration_number }}</p>
              <p>
                <strong>Маршрут №{{ currentAssignment.route.route_number }}:</strong>
                {{ currentAssignment.route.start_point }} - {{ currentAssignment.route.end_point }}
              </p>
              <p><strong>Начало:</strong> {{ displayDate(currentAssignment.startDate) }}</p>
              <p v-if="currentAssignment.endDate"><strong>Окончание:</strong> {{ displayDate(currentAssignment.endDate) }}</p>
              <p v-else>Без даты окончания</p>
            </template>
            <p v-else>Текущее закрепление отсутствует.</p>
          </section>
        </div>
      </v-card-text>
      <v-card-actions class="justify-end px-6 pb-4">
        <v-btn variant="text" color="primary" @click="open = false">Закрыть</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<style scoped>
.details-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}

.details-grid p {
  margin-bottom: 4px;
  overflow-wrap: anywhere;
}

@media (max-width: 599px) {
  .details-grid {
    grid-template-columns: 1fr;
  }
}
</style>
