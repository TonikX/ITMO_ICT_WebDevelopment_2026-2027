<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h2>Происшествия</h2>
      <v-spacer />
      <v-btn v-if="auth.isAdmin" color="#4F10AD" @click="openDialog" prepend-icon="mdi-plus">Добавить</v-btn>
    </div>

    <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>

    <v-table class="incidents-table">
      <thead>
        <tr>
          <th>Восхождение</th>
          <th>Участник</th>
          <th>Происшествие</th>
          <th>Пояснение</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="p in incidentParticipants" :key="p.id">
          <td>{{ ascentLabel(p.ascent) }}</td>
          <td>{{ p.user?.full_name || p.user?.username || '—' }}</td>
          <td>{{ incidentLabel(p.incident) }}</td>
          <td>{{ p.notes || '—' }}</td>
        </tr>
        <tr v-if="!incidentParticipants.length">
          <td colspan="4" class="text-center text-medium-emphasis">Пока нет происшествий</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="dialog" max-width="620">
      <v-card class="pa-6">
        <h3 class="mb-4">Добавить происшествие</h3>

        <v-select
          v-model="form.ascentId"
          :items="ascentOptions"
          item-title="label"
          item-value="id"
          label="Восхождение"
          @update:model-value="onAscentChange"
        />

        <v-select
          v-model="form.participantId"
          :items="participants"
          item-title="label"
          item-value="id"
          label="Участник"
          :disabled="!form.ascentId"
          :loading="loadingParticipants"
          no-data-text="В этом восхождении нет участников"
        />

        <v-select
          v-model="form.incidentId"
          :items="incidentOptions"
          item-title="label"
          item-value="id"
          label="Происшествие"
          @update:model-value="onIncidentSelect"
        />

        <template v-if="form.incidentId === '__new__'">
          <v-text-field v-model="newIncident.name" label="Название типа" maxlength="150" />
          <v-textarea v-model="newIncident.notes" label="Описание типа" rows="2" />
        </template>

        <v-textarea v-model="form.notes" label="Пояснение к случаю" rows="3" />

        <v-alert v-if="formError" type="error" class="mb-3">{{ formError }}</v-alert>

        <v-card-actions>
          <v-spacer />
          <v-btn @click="dialog = false">Отмена</v-btn>
          <v-btn color="#4F10AD" @click="submit" :loading="saving">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<style scoped>
.incidents-table {
  background-color: #e0cff9;
  border-radius: 8px;
  overflow: hidden;
}
.incidents-table :deep(th) {
  background-color: #300571;
  color: #ffffff;
}
.incidents-table :deep(td) {
  color: #160c2c;
}
</style>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { http } from '@/api/http'
import { RESOURCES } from '@/config'
import { auth } from '@/stores/auth'

const allParticipants = ref([])
const incidentParticipants = computed(() =>
  allParticipants.value.filter((p) => p.incident != null)
)

const ascents = ref([])
const ascentsById = ref({}) 
const allIncidents = ref([]) 
const incidentsById = ref({}) 

const error = ref('')

const dialog = ref(false)
const saving = ref(false)
const formError = ref('')
const loadingParticipants = ref(false)
const participants = ref([]) 

const form = reactive({
  ascentId: null,
  participantId: null,
  incidentId: null,
  notes: '',
})
const newIncident = reactive({ name: '', notes: '' })

const ascentOptions = computed(() =>
  ascents.value.map((a) => ({
    id: a.id,
    label: `${a.mountain?.name || '?'} — ${a.status?.name || '?'}`,
  }))
)

const incidentOptions = computed(() => [
  ...allIncidents.value.map((i) => ({ id: i.id, label: i.name })),
  { id: '__new__', label: '+ Добавить новый тип' },
])

function ascentLabel(id) {
  const a = ascentsById.value[id]
  return a?.mountain?.name || `#${id}`
}
function incidentLabel(id) {
  return incidentsById.value[id]?.name || `#${id}`
}

async function loadAll() {
  error.value = ''
  try {
    const [pResp, aResp, iResp] = await Promise.all([
      http.get(RESOURCES.participants),
      http.get(RESOURCES.ascents),
      http.get(RESOURCES.incidents),
    ])
    allParticipants.value = pResp.data.results || pResp.data

    const asc = aResp.data.results || aResp.data
    ascents.value = asc
    ascentsById.value = Object.fromEntries(asc.map((a) => [a.id, a]))

    allIncidents.value = iResp.data.results || iResp.data
    incidentsById.value = Object.fromEntries(allIncidents.value.map((i) => [i.id, i]))
  } catch (e) {
    error.value = `Не удалось загрузить данные: ${e.message}`
  }
}

async function onAscentChange(ascentId) {
  form.participantId = null
  participants.value = []
  if (!ascentId) return
  loadingParticipants.value = true
  try {
    const { data } = await http.get(`${RESOURCES.ascents}${ascentId}/`)
    participants.value = (data.participants || []).map((p) => ({
      id: p.id,
      label:
        (p.user?.full_name || p.user?.username || `#${p.id}`) +
        (p.incident != null ? '  ⚠ уже есть происшествие' : ''),
    }))
  } catch (e) {
    formError.value = 'Не удалось загрузить участников'
  } finally {
    loadingParticipants.value = false
  }
}

function onIncidentSelect(val) {
  if (val !== '__new__') {
    newIncident.name = ''
    newIncident.notes = ''
  }
}

function openDialog() {
  form.ascentId = null
  form.participantId = null
  form.incidentId = null
  form.notes = ''
  newIncident.name = ''
  newIncident.notes = ''
  participants.value = []
  formError.value = ''
  dialog.value = true
}

async function submit() {
  formError.value = ''
  if (!form.ascentId) { formError.value = 'Выберите восхождение'; return }
  if (!form.participantId) { formError.value = 'Выберите участника'; return }
  if (!form.incidentId) { formError.value = 'Выберите происшествие'; return }
  if (form.incidentId === '__new__' && !newIncident.name.trim()) {
    formError.value = 'Укажите название нового типа'
    return
  }

  saving.value = true
  try {
    let incidentId = form.incidentId
    if (incidentId === '__new__') {
      const { data } = await http.post(RESOURCES.incidents, {
        name: newIncident.name.trim(),
        notes: newIncident.notes || null,
      })
      incidentId = data.id
    }

    await http.patch(`${RESOURCES.participants}${form.participantId}/`, {
      incident: incidentId,
      notes: form.notes || null,
    })

    dialog.value = false
    await loadAll()
  } catch (e) {
    formError.value = JSON.stringify(e.response?.data) || e.message || 'Ошибка сохранения'
  } finally {
    saving.value = false
  }
}

onMounted(loadAll)
</script>