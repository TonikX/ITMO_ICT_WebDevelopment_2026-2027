<template>
  <v-container>
    <div class="d-flex align-center mb-3">
      <v-btn color="#4F10AD" @click="$router.back()" prepend-icon="mdi-arrow-left">Назад</v-btn>
      <v-spacer />
      <v-btn v-if="ascent && auth.isAdmin" color="#4F10AD" prepend-icon="mdi-pencil" @click="openEdit" class="mr-2">Редактировать</v-btn>
      <v-btn v-if="ascent && auth.isAdmin" color="error" prepend-icon="mdi-delete" @click="confirmDialog = true">Удалить</v-btn>
    </div>

    <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>

    <v-card v-if="ascent" class="pa-6">
      <h2>{{ ascent.mountain?.name || '—' }}</h2>
      <v-chip color="#e0cff9" class="ma-1">{{ ascent.status?.name || '—' }}</v-chip>

      <v-divider class="my-4" />

      <h3>Даты</h3>
      <div>Планируемые: {{ formatDateTime(ascent.planned_start) }} — {{ formatDateTime(ascent.planned_end) }}</div>
      <div>Фактические: {{ formatDateTime(ascent.actual_start) }} — {{ formatDateTime(ascent.actual_end) }}</div>

      <v-divider class="my-4" />

      <h3>Маршрут</h3>
      <p>{{ ascent.route_description || '—' }}</p>
      <p><strong>Продолжительность:</strong> {{ ascent.duration_hours ?? '—' }} ч</p>

      <v-divider class="my-4" />

      <h3>Итог группы</h3>
      <div>Статус: {{ successLabel(ascent.group_success) }}</div>
      <div v-if="ascent.group_notes">Заметки: {{ ascent.group_notes }}</div>

      <v-divider class="my-4" />

      <h3>Участники</h3>
      <v-list density="compact">
        <v-list-item v-for="p in ascent.participants || []" :key="p.id">
          <v-list-item-title>
            {{ p.user?.full_name || p.user?.username || '—' }}
            <v-chip v-if="p.success == null" size="x-small" color="#EFFD72">не указано</v-chip>
            <v-chip v-else-if="p.success" size="x-small" color="#E2FA00">успех</v-chip>
            <v-chip v-else size="x-small" color="#EFFD72">неудача</v-chip>
            <v-chip v-if="p.is_leader" size="x-small" color="#e0cff9">лидер</v-chip>
          </v-list-item-title>
          <v-list-item-subtitle v-if="p.incident">
            Происшествие #{{ p.incident }} — {{ p.notes }}
          </v-list-item-subtitle>
        </v-list-item>
      </v-list>
    </v-card>

    <v-dialog v-model="dialog" max-width="850">
      <v-card class="pa-6">
        <h3 class="mb-4">Редактирование восхождения</h3>
        <v-select v-model="form.mountain" :items="mountains" item-title="name" item-value="id" label="Гора" />
        <v-select v-model="form.status" :items="statuses" item-title="name" item-value="id" label="Статус" />
        
        <v-text-field v-model="form.route_description" label="Маршрут" />
        <v-text-field v-model.number="form.duration_hours" label="Продолжительность (ч)" type="number" />
        <v-text-field v-model="form.planned_start" label="Планируемое начало" type="datetime-local" />
        <v-text-field v-model="form.planned_end" label="Планируемое завершение" type="datetime-local" />
        <v-text-field v-model="form.actual_start" label="Фактическое начало" type="datetime-local" />
        <v-text-field v-model="form.actual_end" label="Фактическое завершение" type="datetime-local" />

        <v-select v-model="form.group_success" :items="successOptions" item-title="label" item-value="value" label="Итог группы" />
        <v-textarea v-model="form.group_notes" label="Заметки группы" rows="2" />

        <v-divider class="my-5" />

        <div class="d-flex align-center mb-3">
          <h3>Участники</h3>
          <v-spacer />
          <v-btn size="small" color="#4F10AD" prepend-icon="mdi-plus" @click="addParticipant">Добавить</v-btn>
        </div>

        <v-alert v-if="!localParticipants.length" type="info" variant="tonal">Пока нет участников</v-alert>

        <div
          v-for="(p, idx) in localParticipants"
          :key="p.id ?? `new-${idx}`"
          class="mb-3 pa-3"
          style="border: 1px solid #d1c4e9; border-radius: 8px"
        >
          <v-row dense align="center">
            <v-col cols="12" md="4">
              <template v-if="p.id">
                <div class="text-body-1 font-weight-medium">{{ p.user_name }}</div>
              </template>
              <template v-else>
                <v-select
                  v-model="p.user"
                  :items="climbers"
                  item-title="full_name"
                  item-value="id"
                  label="Альпинист"
                  density="compact"
                  hide-details
                />
              </template>
            </v-col>

            <v-col cols="4" md="2">
              <v-checkbox v-model="p.is_leader" label="Лидер" density="compact" hide-details />
            </v-col>

            <v-col cols="8" md="2">
              <v-select
                v-model="p.success"
                :items="successOptions"
                item-title="label"
                item-value="value"
                label="Успех"
                density="compact"
                hide-details
              />
            </v-col>

            <v-col cols="10" md="3">
              <v-select
                v-model="p.incident"
                :items="incidents"
                item-title="name"
                item-value="id"
                label="Происшествие"
                density="compact"
                clearable
                hide-details
              />
            </v-col>

            <v-col cols="2" md="1" class="text-right">
              <v-btn
                icon="mdi-delete"
                size="small"
                color="error"
                variant="text"
                @click="removeParticipant(idx)"
              />
            </v-col>

            <v-col cols="12">
              <v-text-field
                v-model="p.notes"
                label="Пояснение"
                density="compact"
                hide-details
              />
            </v-col>
          </v-row>
        </div>

        <v-alert v-if="formError" type="error" class="mb-3 mt-3">{{ formError }}</v-alert>

        <v-card-actions>
          <v-spacer />
          <v-btn @click="dialog = false">Отмена</v-btn>
          <v-btn color="#4F10AD" @click="save" :loading="saving">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="confirmDialog" max-width="420">
      <v-card class="pa-6">
        <h3 class="mb-3">Удалить восхождение?</h3>
        <p>Действие нельзя отменить. Участники и связанные данные тоже будут удалены.</p>
        <v-card-actions>
          <v-spacer />
          <v-btn @click="confirmDialog = false">Отмена</v-btn>
          <v-btn color="error" @click="deleteAscent" :loading="deleting">Удалить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { http } from '@/api/http'
import { RESOURCES } from '@/config'
import { auth } from '@/stores/auth'

const props = defineProps({ id: String })
const router = useRouter()

const ascent = ref(null)
const error = ref('')

const mountains = ref([])
const statuses = ref([])
const climbers = ref([])
const incidents = ref([])

const dialog = ref(false)
const saving = ref(false)
const formError = ref('')

const confirmDialog = ref(false)
const deleting = ref(false)

const successOptions = [
  { label: 'Не указано', value: 'none' },
  { label: 'Успешно', value: 'yes' },
  { label: 'Неуспешно', value: 'no' },
]

const form = reactive({
  mountain: null,
  status: null,
  route_description: '',
  duration_hours: null,
  planned_start: '',
  planned_end: '',
  actual_start: '',
  actual_end: '',
  group_success: 'none',
  group_notes: '',
})

const localParticipants = ref([])
const deletedIds = ref([])

function successLabel(v) {
  if (v === true) return 'Успешно'
  if (v === false) return 'Неуспешно'
  return 'Не указано'
}

function formatDateTime(value) {
  if (!value) return '—'
  const d = new Date(value)
  if (isNaN(d.getTime())) return value
  const pad = (n) => String(n).padStart(2, '0')
  return `${pad(d.getDate())}.${pad(d.getMonth() + 1)}.${d.getFullYear()} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

function toLocalInput(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  if (isNaN(d.getTime())) return ''
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

function fromLocalInput(val) {
  if (!val) return null
  const d = new Date(val)
  if (isNaN(d.getTime())) return null
  return d.toISOString()
}

function boolToTri(v) {
  return v === true ? 'yes' : v === false ? 'no' : 'none'
}

function triToBool(v) {
  return v === 'yes' ? true : v === 'no' ? false : null
}

async function load() {
  error.value = ''
  try {
    const { data } = await http.get(`${RESOURCES.ascents}${props.id}/`)
    ascent.value = data
  } catch (e) {
    error.value = `Не удалось загрузить восхождение: ${e.message}`
  }
}

async function loadRefs() {
  try {
    const [m, s, c, i] = await Promise.all([
      http.get(RESOURCES.mountains),
      http.get(RESOURCES.statuses),
      http.get(RESOURCES.climbers),
      http.get(RESOURCES.incidents),
    ])
    mountains.value = m.data.results || m.data
    statuses.value  = s.data.results || s.data
    climbers.value  = c.data.results || c.data
    incidents.value = i.data.results || i.data
  } catch (_) { }
}

function openEdit() {
  if (!ascent.value) return
  const a = ascent.value
  form.mountain = a.mountain?.id ?? a.mountain ?? null
  form.status = a.status?.id ?? a.status ?? null
  form.route_description = a.route_description || ''
  form.duration_hours = a.duration_hours ?? null
  form.planned_start = toLocalInput(a.planned_start)
  form.planned_end = toLocalInput(a.planned_end)
  form.actual_start = toLocalInput(a.actual_start)
  form.actual_end = toLocalInput(a.actual_end)
  form.group_success = boolToTri(a.group_success)
  form.group_notes = a.group_notes || ''

  localParticipants.value = (a.participants || []).map((p) => ({
    id: p.id,
    user: p.user?.id ?? null,
    user_name: p.user?.full_name || p.user?.username || `#${p.id}`,
    is_leader: !!p.is_leader,
    success: boolToTri(p.success),
    incident: p.incident || null,
    notes: p.notes || '',
  }))
  deletedIds.value = []

  formError.value = ''
  dialog.value = true
}

function addParticipant() {
  localParticipants.value.push({
    id: null,
    user: null,
    is_leader: false,
    success: 'none',
    incident: null,
    notes: '',
  })
}

function removeParticipant(idx) {
  const p = localParticipants.value[idx]
  if (p.id) deletedIds.value.push(p.id)
  localParticipants.value.splice(idx, 1)
}

async function saveParticipants() {
  for (const id of deletedIds.value) {
    await http.delete(`${RESOURCES.participants}${id}/`)
  }

  for (const p of localParticipants.value) {
    const common = {
      is_leader: !!p.is_leader,
      success: triToBool(p.success),
      incident: p.incident || null,
      notes: p.notes || null,
    }
    if (p.id) {
      await http.patch(`${RESOURCES.participants}${p.id}/`, common)
    } else {
      if (!p.user) throw new Error('У нового участника не выбран альпинист')
      await http.post(RESOURCES.participants, {
        ascent: Number(props.id),
        user_id: p.user,
        ...common,
      })
    }
  }
}

async function save() {
  formError.value = ''
  if (!form.mountain) { formError.value = 'Выберите гору'; return }
  if (!form.status) { formError.value = 'Выберите статус'; return }
  if (!form.planned_start || !form.planned_end) {
    formError.value = 'Укажите планируемые даты'
    return
  }

  saving.value = true
  try {
    await http.patch(`${RESOURCES.ascents}${props.id}/`, {
      mountain: form.mountain,
      status: form.status,
      route_description: form.route_description,
      duration_hours: form.duration_hours,
      planned_start: fromLocalInput(form.planned_start),
      planned_end: fromLocalInput(form.planned_end),
      actual_start: fromLocalInput(form.actual_start),
      actual_end: fromLocalInput(form.actual_end),
      group_success: triToBool(form.group_success),
      group_notes: form.group_notes || null,
    })

    await saveParticipants()

    dialog.value = false
    deletedIds.value = []
    await load()
  } catch (e) {
    formError.value =
      JSON.stringify(e.response?.data) || e.message || 'Ошибка сохранения'
  } finally {
    saving.value = false
  }
}

async function deleteAscent() {
  deleting.value = true
  try {
    await http.delete(`${RESOURCES.ascents}${props.id}/`)
    router.push('/ascents')
  } catch (e) {
    error.value = `Не удалось удалить: ${e.message}`
    confirmDialog.value = false
  } finally {
    deleting.value = false
  }
}

onMounted(() => {
  load()
  loadRefs()
})
</script>