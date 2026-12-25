<template>
  <div>
    <div class="d-flex flex-wrap justify-space-between align-end mb-2 ga-3">
      <div>
        <div class="kasumori-brand-sub mb-1">KASUMORI • FOREST RESIDENCE</div>
        <h1 class="kasumori-page-title">Служащие гостиницы</h1>
      </div>
      <v-btn height="42" class="kasumori-btn" prepend-icon="mdi-account-plus" @click="openHireDialog">
        Принять на работу
      </v-btn>
    </div>
    <hr class="kasumori-divider" />

    <v-alert v-if="errorMsg" variant="flat" class="kasumori-alert-error mb-4" closable @click:close="errorMsg = ''">
      {{ errorMsg }}
    </v-alert>

    <v-card class="kasumori-card pa-4 mb-4">
      <v-switch
        v-model="onlyActive"
        label="Показывать только действующих сотрудников"
        color="#3A4D39"
        hide-details
        density="compact"
      />
    </v-card>

    <v-table class="kasumori-table">
      <thead>
        <tr>
          <th>ФИО служащего</th>
          <th>Дата приёма</th>
          <th>Дата увольнения</th>
          <th>Статус</th>
          <th class="text-right">Действия</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="emp in filteredEmployees" :key="emp.employee_id">
          <td>
            <strong>{{ emp.last_name }} {{ emp.first_name }} {{ emp.middle_name || '' }}</strong>
          </td>
          <td>{{ emp.employments?.[0]?.hire_date || '—' }}</td>
          <td>{{ emp.employments?.[0]?.dismissal_date || '—' }}</td>
          <td>
            <span :class="emp.is_employed ? 'ks-badge ks-badge-success' : 'ks-badge ks-badge-error'">
              {{ emp.is_employed ? 'Работает' : 'Уволен' }}
            </span>
          </td>
          <td class="text-right">
            <div class="d-inline-flex align-center justify-end ga-2">
              <v-btn
                v-if="emp.is_employed"
                size="small"
                class="kasumori-btn-outline"
                height="32"
                @click="openDismissDialog(emp)"
              >
                Уволить
              </v-btn>
              <v-btn size="small" variant="text" color="#4B4843" @click="openEditDialog(emp)">
                Изменить
              </v-btn>
              <v-btn size="small" variant="text" color="#C25E3E" @click="deleteEmployee(emp)">
                Удалить
              </v-btn>
            </div>
          </td>
        </tr>
        <tr v-if="!filteredEmployees.length">
          <td colspan="5" class="text-center py-6" style="color: #99948D;">Служащие не найдены</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="hireDialog" max-width="480">
      <v-card class="kasumori-card pa-6">
        <div class="kasumori-section-title mb-4">Приём нового служащего</div>
        <v-form @submit.prevent="submitHire">
          <div class="mb-3">
            <label class="kasumori-label">Фамилия</label>
            <v-text-field v-model="hireForm.last_name" placeholder="Иванова" variant="outlined" density="compact" single-line hide-details class="kasumori-input" required />
          </div>
          <div class="mb-3">
            <label class="kasumori-label">Имя</label>
            <v-text-field v-model="hireForm.first_name" placeholder="Мария" variant="outlined" density="compact" single-line hide-details class="kasumori-input" required />
          </div>
          <div class="mb-3">
            <label class="kasumori-label">Отчество</label>
            <v-text-field v-model="hireForm.middle_name" placeholder="Сергеевна" variant="outlined" density="compact" single-line hide-details class="kasumori-input" />
          </div>
          <div class="mb-5">
            <label class="kasumori-label">Дата приёма на работу</label>
            <v-text-field v-model="hireForm.hire_date" type="date" variant="outlined" density="compact" single-line hide-details class="kasumori-input" required />
          </div>
          <div class="d-flex justify-end ga-2">
            <v-btn class="kasumori-btn-outline" height="40" @click="hireDialog = false">Отмена</v-btn>
            <v-btn type="submit" class="kasumori-btn" height="40" :loading="saving" :disabled="!hireForm.last_name || !hireForm.first_name">
              Оформить
            </v-btn>
          </div>
        </v-form>
      </v-card>
    </v-dialog>

    <v-dialog v-model="editDialog" max-width="460">
      <v-card class="kasumori-card pa-6">
        <div class="kasumori-section-title mb-4">Редактировать данные служащего</div>
        <v-form @submit.prevent="submitEdit">
          <div class="mb-3">
            <label class="kasumori-label">Фамилия</label>
            <v-text-field v-model="editForm.last_name" variant="outlined" density="compact" single-line hide-details class="kasumori-input" required />
          </div>
          <div class="mb-3">
            <label class="kasumori-label">Имя</label>
            <v-text-field v-model="editForm.first_name" variant="outlined" density="compact" single-line hide-details class="kasumori-input" required />
          </div>
          <div class="mb-5">
            <label class="kasumori-label">Отчество</label>
            <v-text-field v-model="editForm.middle_name" variant="outlined" density="compact" single-line hide-details class="kasumori-input" />
          </div>
          <div class="d-flex justify-end ga-2">
            <v-btn class="kasumori-btn-outline" height="40" @click="editDialog = false">Отмена</v-btn>
            <v-btn type="submit" class="kasumori-btn" height="40" :loading="saving">Сохранить</v-btn>
          </div>
        </v-form>
      </v-card>
    </v-dialog>

    <v-dialog v-model="dismissDialog" max-width="420">
      <v-card class="kasumori-card pa-6">
        <div class="kasumori-section-title mb-3">Увольнение служащего</div>
        <p class="mb-4" style="font-size: 13px; color: #4B4843;">
          Сотрудник: <strong>{{ selectedEmp?.last_name }} {{ selectedEmp?.first_name }}</strong>
        </p>
        <v-form @submit.prevent="submitDismiss">
          <div class="mb-5">
            <label class="kasumori-label">Дата увольнения</label>
            <v-text-field v-model="dismissalDate" type="date" variant="outlined" density="compact" single-line hide-details class="kasumori-input" required />
          </div>
          <div class="d-flex justify-end ga-2">
            <v-btn class="kasumori-btn-outline" height="40" @click="dismissDialog = false">Отмена</v-btn>
            <v-btn type="submit" class="kasumori-btn" height="40" :loading="saving">Подтвердить увольнение</v-btn>
          </div>
        </v-form>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { formatApiError } from '@/services/api'

const employees = ref([])
const onlyActive = ref(false)
const errorMsg = ref('')
const saving = ref(false)

const todayStr = () => new Date().toISOString().slice(0, 10)

const hireDialog = ref(false)
const hireForm = ref({ last_name: '', first_name: '', middle_name: '', hire_date: todayStr() })

const editDialog = ref(false)
const selectedEmp = ref(null)
const editForm = ref({ last_name: '', first_name: '', middle_name: '' })

const dismissDialog = ref(false)
const dismissalDate = ref(todayStr())

const filteredEmployees = computed(() => {
  if (!onlyActive.value) return employees.value
  return employees.value.filter((e) => e.is_employed)
})

async function loadEmployees() {
  try {
    const res = await api.get('/api/employees/')
    employees.value = res.data
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

function openHireDialog() {
  hireForm.value = { last_name: '', first_name: '', middle_name: '', hire_date: todayStr() }
  hireDialog.value = true
}

async function submitHire() {
  errorMsg.value = ''
  saving.value = true
  try {
    await api.post('/api/employees/hire/', hireForm.value)
    hireDialog.value = false
    await loadEmployees()
  } catch (err) {
    errorMsg.value = formatApiError(err)
  } finally {
    saving.value = false
  }
}

function openEditDialog(emp) {
  selectedEmp.value = emp
  editForm.value = {
    last_name: emp.last_name,
    first_name: emp.first_name,
    middle_name: emp.middle_name || '',
  }
  editDialog.value = true
}

async function submitEdit() {
  if (!selectedEmp.value) return
  errorMsg.value = ''
  saving.value = true
  try {
    await api.patch(`/api/employees/${selectedEmp.value.employee_id}/`, editForm.value)
    editDialog.value = false
    await loadEmployees()
  } catch (err) {
    errorMsg.value = formatApiError(err)
  } finally {
    saving.value = false
  }
}

function openDismissDialog(emp) {
  selectedEmp.value = emp
  dismissalDate.value = todayStr()
  dismissDialog.value = true
}

async function submitDismiss() {
  if (!selectedEmp.value) return
  errorMsg.value = ''
  saving.value = true
  try {
    await api.post(`/api/employees/${selectedEmp.value.employee_id}/dismiss/`, {
      dismissal_date: dismissalDate.value,
    })
    dismissDialog.value = false
    await loadEmployees()
  } catch (err) {
    errorMsg.value = formatApiError(err)
  } finally {
    saving.value = false
  }
}

async function deleteEmployee(emp) {
  if (!confirm(`Удалить сотрудника ${emp.last_name} ${emp.first_name}?`)) return
  errorMsg.value = ''
  try {
    await api.delete(`/api/employees/${emp.employee_id}/`)
    await loadEmployees()
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

onMounted(loadEmployees)
</script>