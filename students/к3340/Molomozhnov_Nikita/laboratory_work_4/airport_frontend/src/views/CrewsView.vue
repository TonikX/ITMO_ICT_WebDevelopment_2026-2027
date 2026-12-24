<template>
  <div>
    <div class="d-flex align-center mb-4">
      <h1>Экипажи</h1>
      <v-spacer />
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreateCrew">Новый экипаж</v-btn>
    </div>

    <v-expansion-panels>
      <v-expansion-panel v-for="c in crews" :key="c.id">
        <v-expansion-panel-title>
          <div class="d-flex align-center" style="gap: 12px">
            <strong>{{ c.name }}</strong>
            <v-chip size="small">{{ membersOf(c.id).length }} чел.</v-chip>
          </div>
        </v-expansion-panel-title>

        <v-expansion-panel-text>
          <v-table density="compact" class="mb-3">
            <thead>
              <tr>
                <th>Сотрудник</th>
                <th>Роль</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="m in membersOf(c.id)" :key="m.id">
                <td>{{ employeeName(m.employee) }}</td>
                <td>{{ m.role }}</td>
                <td class="text-right">
                  <v-btn
                    icon="mdi-delete"
                    size="small"
                    variant="text"
                    color="red"
                    @click="removeMember(m)"
                  />
                </td>
              </tr>
              <tr v-if="membersOf(c.id).length === 0">
                <td colspan="3" class="text-medium-emphasis">Участников нет</td>
              </tr>
            </tbody>
          </v-table>

          <div class="d-flex align-center" style="gap: 8px">
            <v-select
              label="Сотрудник"
              v-model="newMember[c.id].employee"
              :items="employees"
              item-title="full_name"
              item-value="id"
              density="compact"
              hide-details
              style="max-width: 300px"
            />
            <v-select
              label="Роль"
              v-model="newMember[c.id].role"
              :items="roles"
              density="compact"
              hide-details
              style="max-width: 220px"
            />
            <v-btn color="primary" prepend-icon="mdi-account-plus" @click="addMember(c)">
              Добавить
            </v-btn>
            <v-spacer />
            <v-btn variant="text" color="red" prepend-icon="mdi-delete" @click="removeCrew(c)">
              Удалить экипаж
            </v-btn>
          </div>
        </v-expansion-panel-text>
      </v-expansion-panel>
    </v-expansion-panels>

    <v-dialog v-model="crewDialog" max-width="400">
      <v-card>
        <v-card-title>Новый экипаж</v-card-title>
        <v-card-text>
          <v-text-field label="Название экипажа" v-model="crewName" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="crewDialog = false">Отмена</v-btn>
          <v-btn color="primary" @click="createCrew">Создать</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import http from '@/api/http'

const crews = ref([])
const members = ref([])
const employees = ref([])
const crewDialog = ref(false)
const crewName = ref('')

const roles = ['Пилот', 'Второй пилот', 'Бортпроводник', 'Стюард', 'Техник']

// newMember[crewId] = { employee, role }
const newMember = reactive({})

function ensureNewMember(crewId) {
  if (!newMember[crewId]) {
    newMember[crewId] = { employee: null, role: 'Пилот' }
  }
}

function membersOf(crewId) {
  return members.value.filter((m) => m.crew === crewId)
}

function employeeName(id) {
  return employees.value.find((e) => e.id === id)?.full_name || id
}

async function load() {
  const [c, m, e] = await Promise.all([
    http.get('/api/airport/crews/'),
    http.get('/api/airport/crew-members/'),
    http.get('/api/airport/employees/'),
  ])
  crews.value = c.data
  members.value = m.data
  employees.value = e.data
  crews.value.forEach((c) => ensureNewMember(c.id))
}

function openCreateCrew() {
  crewName.value = ''
  crewDialog.value = true
}

async function createCrew() {
  try {
    await http.post('/api/airport/crews/', { name: crewName.value })
    crewDialog.value = false
    await load()
  } catch (e) {
    alert('Ошибка: ' + JSON.stringify(e.response?.data || e.message))
  }
}

async function removeCrew(c) {
  if (!confirm(`Удалить экипаж «${c.name}»?`)) return
  try {
    await http.delete(`/api/airport/crews/${c.id}/`)
    await load()
  } catch (e) {
    alert('Ошибка: ' + JSON.stringify(e.response?.data || e.message))
  }
}

async function addMember(c) {
  ensureNewMember(c.id)
  const payload = {
    crew: c.id,
    employee: newMember[c.id].employee,
    role: newMember[c.id].role,
  }
  if (!payload.employee) {
    alert('Выберите сотрудника')
    return
  }
  try {
    await http.post('/api/airport/crew-members/', payload)
    newMember[c.id].employee = null
    await load()
  } catch (e) {
    alert('Ошибка: ' + JSON.stringify(e.response?.data || e.message))
  }
}

async function removeMember(m) {
  if (!confirm(`Убрать ${employeeName(m.employee)} из экипажа?`)) return
  try {
    await http.delete(`/api/airport/crew-members/${m.id}/`)
    await load()
  } catch (e) {
    alert('Ошибка: ' + JSON.stringify(e.response?.data || e.message))
  }
}

onMounted(load)
</script>