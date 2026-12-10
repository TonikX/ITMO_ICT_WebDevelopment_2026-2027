<script setup>
import { computed, onMounted, ref } from 'vue'
import { api } from '../api'
import { currentUser } from '../session'

const date = ref('')
const cancelId = ref(null)
const pendingId = ref(null)
const loading = ref(true)
const error = ref('')
const appointments = ref([])
const isStaff = computed(() => currentUser.value.is_staff)

const visibleAppointments = computed(() => {
  const matching = appointments.value.filter(
    (appointment) => !date.value || appointment.date_time.startsWith(date.value),
  )
  return [
    ...matching.filter((appointment) => isPlanned(appointment)),
    ...matching.filter((appointment) => !isPlanned(appointment)),
  ]
})

const activeCount = computed(() =>
  visibleAppointments.value.filter((appointment) => appointment.status !== 'cancelled').length,
)

const money = new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB' })

function formatDate(value) {
  return value.slice(0, 10).split('-').reverse().join('.')
}

function priceOf(service) {
  return service.quantity * Number(service.price_at_appointment)
}

function totalCost(services) {
  return services.reduce((total, service) => total + priceOf(service), 0)
}

function isPlanned(appointment) {
  return appointment.status === 'planned'
}

async function loadAppointments() {
  loading.value = true
  try {
    appointments.value = await api('/api/appointments/')
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
}

async function changeStatus(appointment, status) {
  pendingId.value = appointment.id
  error.value = ''
  try {
    const updated = await api(`/api/appointments/${appointment.id}/status/`, {
      method: 'POST',
      data: { status },
    })
    const index = appointments.value.findIndex((item) => item.id === updated.id)
    appointments.value[index] = updated
    cancelId.value = null
  } catch (requestError) {
    error.value = requestError.message
    if ([400, 404, 409].includes(requestError.status)) await loadAppointments()
  } finally {
    pendingId.value = null
  }
}

function canRecordPayment(appointment) {
  return isStaff.value && appointment.status === 'completed' && !appointment.is_paid
}

async function recordPayment(appointment) {
  if (pendingId.value !== null) return

  pendingId.value = appointment.id
  error.value = ''

  try {
    await api('/api/payments/', {
      method: 'POST',
      data: {
        appointment: appointment.id,
        amount: totalCost(appointment.appointment_services).toFixed(2),
        date_time: new Date().toISOString(),
        payment_method: 'Не указан',
      },
    })

    appointment.is_paid = true
  } catch (requestError) {
    error.value = requestError.message
    if ([400, 404, 409].includes(requestError.status)) await loadAppointments()
  } finally {
    pendingId.value = null
  }
}

onMounted(loadAppointments)
</script>

<template>
  <section class="appointments-page">
    <h1>{{ isStaff ? 'Приёмы' : 'Мои записи' }}</h1>

    <VCard class="panel" color="surface" rounded="xl" elevation="0">
      <div class="filters">
        <label>
          Дата приёма
          <input v-model="date" type="date" @change="cancelId = null" />
        </label>
      </div>

      <p v-if="error" role="alert">{{ error }}</p>
      <p v-if="loading" role="status">Загрузка записей…</p>
      <p v-else-if="visibleAppointments.length" class="count">
        Записей {{ date ? 'за день' : 'всего' }} <strong>{{ visibleAppointments.length }}</strong>.
        Без отменённых <strong>{{ activeCount }}</strong>.
      </p>

      <div v-if="!loading && visibleAppointments.length" class="table-scroll">
        <table>
          <thead>
          <tr>
            <th scope="col">Дата и время</th>
            <th v-if="isStaff" scope="col">Пациент</th>
            <th scope="col">Врач / кабинет</th>
            <th scope="col">Статус</th>
            <th scope="col">Оплата</th>
            <th scope="col">Услуги</th>
            <th scope="col">Действия</th>
          </tr>
          </thead>

          <tbody>
          <tr
              v-for="appointment in visibleAppointments"
              :key="appointment.id"
          >
            <td>
              {{ formatDate(appointment.date_time) }}
              <span class="muted room">{{ appointment.date_time.slice(11, 16) }}</span>
            </td>

            <td v-if="isStaff">{{ appointment.patient_name }}</td>

            <td>
              {{ appointment.doctor_name }}
              <span class="muted room">
                  Кабинет {{ appointment.cabinet_number }}
                </span>
            </td>

            <td>
                <span class="status" :class="appointment.status">
                  {{ appointment.status_label }}
                </span>
            </td>

            <td :class="appointment.is_paid ? 'paid' : 'unpaid'">
              {{ appointment.is_paid ? 'Оплачено' : 'Не оплачено' }}
            </td>

            <td>
              <details v-if="appointment.appointment_services.length">
                <summary>
                  {{ money.format(totalCost(appointment.appointment_services)) }}
                </summary>

                <ul>
                  <li
                      v-for="service in appointment.appointment_services"
                      :key="service.id"
                  >
                    {{ service.service_info.name }} × {{ service.quantity }} · {{ money.format(priceOf(service)) }}
                  </li>
                </ul>
              </details>
              <span v-else class="muted">—</span>
            </td>

            <td>
              <div class="actions">
                <VBtn
                    v-if="isStaff && isPlanned(appointment) && cancelId !== appointment.id"
                    size="small"
                    color="primary"
                    :disabled="pendingId !== null"
                    @click="changeStatus(appointment, 'completed')"
                >
                  Завершить приём
                </VBtn>

                <VBtn
                    v-if="isPlanned(appointment) && cancelId !== appointment.id"
                    size="small"
                    variant="outlined"
                    color="secondary"
                    :disabled="pendingId !== null"
                    @click="cancelId = appointment.id"
                >
                  Отменить запись
                </VBtn>

                <div
                    v-if="cancelId === appointment.id && isPlanned(appointment)"
                    class="confirmation"
                >
                  <p>
                    Отменить запись на {{ formatDate(appointment.date_time) }}
                    в {{ appointment.date_time.slice(11, 16) }}?
                  </p>

                  <div class="actions">
                    <VBtn
                        size="small"
                        color="primary"
                        :loading="pendingId === appointment.id"
                        :disabled="pendingId !== null"
                        @click="changeStatus(appointment, 'cancelled')"
                    >
                      Да, отменить
                    </VBtn>

                    <VBtn
                        size="small"
                        variant="text"
                        color="secondary"
                        :disabled="pendingId !== null"
                        @click="cancelId = null"
                    >
                      Оставить запись
                    </VBtn>
                  </div>
                </div>

                <VBtn
                    v-if="canRecordPayment(appointment)"
                    type="button"
                    size="small"
                    variant="outlined"
                    color="secondary"
                    :loading="pendingId === appointment.id"
                    :disabled="pendingId !== null"
                    @click="recordPayment(appointment)"
                >
                  Подтвердить оплату
                </VBtn>

                <span v-else-if="!isPlanned(appointment)" class="muted">—</span>
              </div>
            </td>
          </tr>
          </tbody>
        </table>
      </div>

      <p v-else-if="!loading && !error">
        {{ date ? 'На выбранную дату записей нет.' : 'Записей пока нет.' }}
      </p>
    </VCard>
  </section>
</template>

<style scoped>
.appointments-page {
  width: min(100%, 1400px);
  margin: 0 auto;
  padding: 32px 24px;
}

.panel {
  margin-top: 20px;
  padding: 24px;
  border: 1px solid #30303a;
}

.filters,
.actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.filters {
  margin-bottom: 20px;
}

label {
  display: grid;
  gap: 8px;
  max-width: 100%;
  color: #a6a6b3;
}

input {
  max-width: 100%;
  padding: 10px 12px;
  border: 1px solid #575765;
  border-radius: 8px;
  background: #101014;
  color: #f4f4f7;
  color-scheme: dark;
}

input:focus-visible {
  outline: 2px solid #c4b5fd;
  outline-offset: 2px;
}

.count {
  margin-bottom: 16px;
}

.table-scroll {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}

th,
td {
  padding: 14px 12px;
  border-bottom: 1px solid #30303a;
  vertical-align: top;
}

th,
.muted {
  color: #a6a6b3;
}

.room {
  display: block;
  margin-top: 4px;
}

summary {
  color: #c4b5fd;
  cursor: pointer;
  white-space: nowrap;
}

details ul {
  min-width: 180px;
  margin-top: 8px;
  padding-left: 20px;
}

.status {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 6px;
  white-space: nowrap;
}

.planned {
  background: #2b2142;
  color: #c4b5fd;
}

.completed {
  background: #1c3528;
  color: #86efac;
}

.cancelled {
  background: #40232b;
  color: #fda4af;
}

.paid {
  color: #86efac;
}

.unpaid {
  color: #fcd34d;
}

.confirmation {
  min-width: 220px;
}

.confirmation p {
  margin-bottom: 10px;
}
</style>