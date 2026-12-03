<script setup>
import { computed, onMounted, ref } from 'vue'
import { api } from '../api'

const patients = ref([])
const cards = ref([])
const visits = ref([])
const search = ref('')
const selectedId = ref(null)
const loading = ref(true)
const error = ref('')

const visiblePatients = computed(() => {
  const query = search.value.trim().toLowerCase()
  const digits = query.replace(/\D/g, '')

  return patients.value.filter((patient) =>
    fullName(patient).toLowerCase().includes(query)
    || (digits && patient.phone.replace(/\D/g, '').includes(digits)),
  )
})

const selectedPatient = computed(() =>
  visiblePatients.value.find((patient) => patient.id === selectedId.value)
  ?? visiblePatients.value[0],
)

const selectedCard = computed(() =>
  cards.value.find((card) => card.patient === selectedPatient.value?.id),
)

const selectedVisits = computed(() =>
  visits.value.filter((visit) => visit.medical_card === selectedCard.value?.id),
)

function fullName(patient) {
  return [patient.last_name, patient.first_name, patient.middle_name].filter(Boolean).join(' ')
}

function formatDate(value) {
  return value.slice(0, 10).split('-').reverse().join('.')
}

onMounted(async () => {
  try {
    const [patientList, cardList, appointmentList] = await Promise.all([
      api('/api/patients/'),
      api('/api/medical-cards/'),
      api('/api/appointments/'),
    ])
    patients.value = patientList
    cards.value = cardList
    visits.value = appointmentList.filter((visit) => visit.status === 'completed').reverse()
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <section class="patients-page">
    <h1>Пациенты и медкарты</h1>

    <div class="patients-grid">
      <VCard class="panel" color="surface" rounded="xl" elevation="0">
        <VTextField
            v-model="search"
            label="Поиск по ФИО или телефону"
            variant="outlined"
            color="secondary"
            hide-details
        />

        <p v-if="loading" class="muted empty" role="status">Загрузка пациентов…</p>
        <p v-else-if="error" class="empty" role="alert">{{ error }}</p>
        <ul v-else-if="visiblePatients.length" class="patient-list">
          <li v-for="patient in visiblePatients" :key="patient.id">
            <button
                type="button"
                class="patient-button"
                :aria-pressed="selectedPatient?.id === patient.id"
                @click="selectedId = patient.id"
            >
              <strong>{{ fullName(patient) }}</strong>
              <span class="muted">{{ patient.phone }}</span>
            </button>
          </li>
        </ul>
        <p v-else class="muted empty">Пациенты не найдены.</p>
      </VCard>

      <VCard v-if="selectedPatient" class="panel" color="surface" rounded="xl" elevation="0">
        <p class="muted">{{ selectedCard ? `Медкарта № ${selectedCard.number}` : 'Медкарта не заведена' }}</p>
        <h2>{{ fullName(selectedPatient) }}</h2>
        <p class="muted">Дата рождения {{ formatDate(selectedPatient.birth_date) }}</p>

        <h3>История приёмов</h3>
        <p v-if="!selectedVisits.length" class="muted">Завершённых приёмов пока нет.</p>
        <article v-for="visit in selectedVisits" :key="visit.id" class="visit">
          <strong>{{ formatDate(visit.date_time) }} · {{ visit.doctor_name }}</strong>
          <p>Диагноз — {{ visit.diagnosis || 'не указан' }}</p>
          <p>Состояние — {{ visit.current_condition || 'не указано' }}</p>
          <p>Рекомендации — {{ visit.recommendations || 'не указаны' }}</p>
        </article>
      </VCard>
    </div>
  </section>
</template>

<style scoped>
.patients-page {
  width: min(100%, 1080px);
  margin: 0 auto;
  padding: 32px 24px;
}

.patients-grid {
  display: grid;
  grid-template-columns: minmax(250px, 1fr) minmax(0, 2fr);
  align-items: start;
  gap: 20px;
  margin-top: 20px;
}

.panel {
  padding: 24px;
  border: 1px solid #30303a;
}

.patient-list {
  display: grid;
  gap: 8px;
  margin-top: 16px;
  padding: 0;
  list-style: none;
}

.patient-button {
  display: grid;
  gap: 4px;
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #30303a;
  border-radius: 8px;
  text-align: left;
}

.patient-button[aria-pressed="true"] {
  border-color: #a78bfa;
  background: #2b2142;
}

.muted {
  color: #a6a6b3;
}

h3, .empty {
  margin-top: 20px;
}

.visit {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #30303a;
}

.visit p {
  margin-top: 4px;
}

@media (max-width: 700px) {
  .patients-grid {
    grid-template-columns: 1fr;
  }
}
</style>