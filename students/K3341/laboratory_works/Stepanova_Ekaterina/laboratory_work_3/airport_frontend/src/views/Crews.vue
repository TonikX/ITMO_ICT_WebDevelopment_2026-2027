<template>
  <v-container>
    <h1 class="mb-5">Управление экипажами</h1>

    <v-btn color="primary" class="mb-5" @click="openForm">
      Создать экипаж
    </v-btn>

    <!-- Форма добавления экипажа -->
    <v-card v-if="showForm" class="pa-4 mb-5">
      <h2 class="mb-3">Новый экипаж</h2>

      <v-text-field
        label="Название экипажа"
        v-model="crewName"
        variant="outlined"
      />

      <v-btn color="primary" class="mr-2" @click="saveCrew">Сохранить</v-btn>
      <v-btn color="grey" variant="outlined" @click="showForm = false">Отмена</v-btn>
    </v-card>

    <p v-if="loading">Загрузка данных...</p>
    <p v-if="errorMessage" class="text-error mb-3">{{ errorMessage }}</p>

    <!-- Список экипажей -->
    <v-card
      v-for="crew in crews"
      :key="crew.crew_id"
      class="pa-4 mb-4"
    >
      <h2>{{ crew.crew_name }}</h2>

      <h3 class="mt-4 mb-2">Состав экипажа</h3>

      <v-table>
        <thead>
          <tr>
            <th>Сотрудник</th>
            <th>Должность</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="member in crew.members" :key="member.employee_id">
            <td>{{ member.full_name }}</td>
            <td>{{ getMemberPosition(crew.crew_id, member.employee_id) }}</td>
          </tr>
          <tr v-if="!crew.members?.length">
            <td colspan="2">В экипаже пока нет сотрудников</td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <p v-if="!loading && !crews.length">
      Экипажей пока нет
    </p>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api/axios'

const crews = ref([])
const crewMembers = ref([])
const positions = ref([])

const showForm = ref(false)
const loading = ref(false)
const errorMessage = ref('')
const crewName = ref('')

async function loadData() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [crewsRes, membersRes, positionsRes] = await Promise.all([
      api.get('crews/'),
      api.get('crew-members/'),
      api.get('positions/')
    ])

    crews.value = crewsRes.data
    crewMembers.value = membersRes.data
    positions.value = positionsRes.data
  } catch {
    errorMessage.value = 'Не удалось загрузить экипажи'
  } finally {
    loading.value = false
  }
}

function getMemberPosition(crewId, employeeId) {
  const member = crewMembers.value.find(
    item => item.crew === crewId && item.employee === employeeId
  )
  if (!member) return 'Не назначена'

  const position = positions.value.find(
    item => item.position_id === member.position
  )
  return position?.position_name || 'Не указана'
}

function openForm() {
  crewName.value = ''
  errorMessage.value = ''
  showForm.value = true
}

async function saveCrew() {
  if (!crewName.value.trim()) {
    errorMessage.value = 'Введите название экипажа'
    return
  }

  try {
    await api.post('crews/create/', { crew_name: crewName.value })
    showForm.value = false
    await loadData()
  } catch {
    errorMessage.value = 'Не удалось сохранить экипаж'
  }
}

onMounted(loadData)
</script>
