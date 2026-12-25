<!--
  Экран читальных залов (/halls): обзор вместимости, загруженности читателями и фонда, CRUD для библиотекаря.
  Эндпоинты: GET/POST /api/halls/, PATCH/DELETE /api/halls/{id}/.
-->
<template>
  <div>
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-5">
      <div>
        <h1 class="text-h5 font-weight-bold">Читальные залы</h1>
        <p class="text-body-2 text-medium-emphasis mb-0">
          Вместимость залов, текущая загруженность читателями и объём книжного фонда
        </p>
      </div>
      <v-btn
        v-if="auth.isLibrarian"
        color="primary"
        prepend-icon="mdi-domain-plus"
        @click="openCreateDialog"
      >
        Добавить зал
      </v-btn>
    </div>

    <!-- Поиск и сортировка -->
    <v-card class="mb-5" variant="outlined">
      <v-card-text>
        <v-row dense align="center">
          <v-col cols="12" sm="7" md="6">
            <v-text-field
              v-model="search"
              label="Поиск по названию зала"
              prepend-inner-icon="mdi-magnify"
              variant="outlined"
              density="compact"
              clearable
              hide-details
              @keyup.enter="fetchHalls"
            />
          </v-col>
          <v-col cols="12" sm="5" md="4">
            <v-select
              v-model="ordering"
              :items="orderingOptions"
              item-title="title"
              item-value="value"
              label="Сортировка"
              prepend-inner-icon="mdi-sort"
              variant="outlined"
              density="compact"
              hide-details
            />
          </v-col>
          <v-col cols="12" md="2" class="d-flex justify-end">
            <v-btn
              color="secondary"
              variant="tonal"
              prepend-icon="mdi-refresh"
              :loading="loading"
              @click="fetchHalls"
            >
              Обновить
            </v-btn>
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>

    <v-progress-linear v-if="loading" indeterminate color="primary" class="mb-4" />

    <v-alert
      v-if="!loading && halls.length === 0"
      type="info"
      variant="tonal"
    >
      Читальные залы не найдены.
    </v-alert>

    <!-- Карточки читальных залов -->
    <v-row v-else>
      <v-col
        v-for="hall in halls"
        :key="hall.id"
        cols="12"
        md="6"
        lg="4"
      >
        <v-card variant="outlined" class="h-100 d-flex flex-column hall-card">
          <v-card-item>
            <template #prepend>
              <v-avatar color="primary" variant="tonal" rounded="lg" size="44">
                <span class="text-subtitle-1 font-weight-bold">№{{ hall.number }}</span>
              </v-avatar>
            </template>
            <v-card-title class="text-wrap">
              <router-link
                :to="`/halls/${hall.id}`"
                class="text-primary text-decoration-none hall-link"
              >
                {{ hall.name }}
              </router-link>
            </v-card-title>
            <v-card-subtitle>
              Вместимость: {{ hall.capacity }} мест
            </v-card-subtitle>
          </v-card-item>

          <v-card-text class="flex-grow-1">
            <!-- Индикатор заполненности читателями -->
            <div class="mb-4">
              <div class="d-flex justify-space-between align-center text-body-2 mb-1">
                <span class="text-medium-emphasis">Закреплено читателей</span>
                <span class="font-weight-medium">
                  {{ hall.current_readers_count }} / {{ hall.capacity }}
                  ({{ occupancyPercent(hall) }}%)
                </span>
              </div>
              <v-progress-linear
                :model-value="Math.min(occupancyPercent(hall), 100)"
                :color="occupancyColor(hall)"
                height="8"
                rounded
              />
            </div>

            <!-- Счётчики -->
            <div class="d-flex flex-wrap ga-2">
              <v-chip
                size="small"
                color="secondary"
                variant="tonal"
                prepend-icon="mdi-account-group-outline"
              >
                Читателей: {{ hall.current_readers_count }}
              </v-chip>
              <v-chip
                size="small"
                color="primary"
                variant="tonal"
                prepend-icon="mdi-bookshelf"
              >
                Экземпляров фонда: {{ hall.current_copies_count }}
              </v-chip>
            </div>
          </v-card-text>

          <v-divider />

          <v-card-actions class="px-4 py-2">
            <v-btn
              :to="`/halls/${hall.id}`"
              color="primary"
              variant="tonal"
              size="small"
              prepend-icon="mdi-door-open"
            >
              Открыть зал
            </v-btn>
            <v-spacer />
            <template v-if="auth.isLibrarian">
              <v-btn
                icon="mdi-pencil-outline"
                size="small"
                variant="text"
                color="secondary"
                title="Редактировать"
                @click="openEditDialog(hall)"
              />
              <v-btn
                icon="mdi-delete-outline"
                size="small"
                variant="text"
                color="error"
                title="Удалить"
                @click="openDeleteDialog(hall)"
              />
            </template>
          </v-card-actions>
        </v-card>
      </v-col>
    </v-row>

    <!-- Диалог создания / редактирования зала -->
    <v-dialog v-model="formDialog" max-width="480" persistent>
      <v-card>
        <v-card-title class="d-flex align-center justify-space-between">
          <span>{{ editingHall ? 'Редактирование зала' : 'Новый читальный зал' }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" @click="closeFormDialog" />
        </v-card-title>
        <v-divider />
        <v-form ref="formRef" @submit.prevent="saveHall">
          <v-card-text class="pt-4">
            <v-text-field
              v-model.number="form.number"
              label="Номер зала *"
              type="number"
              variant="outlined"
              density="comfortable"
              class="mb-3"
              :rules="[rules.required, rules.positiveInt]"
            />

            <v-text-field
              v-model.trim="form.name"
              label="Название зала *"
              variant="outlined"
              density="comfortable"
              class="mb-3"
              :rules="[rules.required, rules.max150]"
            />

            <v-text-field
              v-model.number="form.capacity"
              label="Вместимость (мест) *"
              type="number"
              variant="outlined"
              density="comfortable"
              :rules="[rules.required, rules.positiveInt]"
            />
          </v-card-text>
          <v-divider />
          <v-card-actions class="pa-4">
            <v-spacer />
            <v-btn variant="text" :disabled="saving" @click="closeFormDialog">
              Отмена
            </v-btn>
            <v-btn color="primary" variant="flat" type="submit" :loading="saving">
              {{ editingHall ? 'Сохранить' : 'Добавить' }}
            </v-btn>
          </v-card-actions>
        </v-form>
      </v-card>
    </v-dialog>

    <!-- Диалог подтверждения удаления -->
    <v-dialog v-model="deleteDialog" max-width="460">
      <v-card>
        <v-card-title class="text-h6">Удалить читальный зал?</v-card-title>
        <v-card-text>
          Вы действительно хотите удалить
          <strong>Зал №{{ hallToDelete?.number }} — {{ hallToDelete?.name }}</strong>?
          <v-alert
            v-if="hallToDelete && (hallToDelete.current_readers_count > 0 || hallToDelete.current_copies_count > 0)"
            type="warning"
            variant="tonal"
            density="compact"
            class="mt-3"
          >
            В зале есть закреплённые читатели или экземпляры фонда — удаление может быть запрещено сервером.
          </v-alert>
        </v-card-text>
        <v-card-actions class="pa-4">
          <v-spacer />
          <v-btn variant="text" :disabled="deleting" @click="deleteDialog = false">
            Отмена
          </v-btn>
          <v-btn color="error" variant="flat" :loading="deleting" @click="confirmDelete">
            Удалить
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useNotifyStore } from '../stores/notify'
import { createHall, deleteHall, getHalls, updateHall } from '../api/library'

const auth = useAuthStore()
const notify = useNotifyStore()

const halls = ref([])
const loading = ref(false)
const saving = ref(false)
const deleting = ref(false)

const search = ref('')
const ordering = ref('number')

const orderingOptions = [
  { title: 'Номер зала (по возрастанию)', value: 'number' },
  { title: 'Номер зала (по убыванию)', value: '-number' },
  { title: 'Вместимость (по возрастанию)', value: 'capacity' },
  { title: 'Вместимость (по убыванию)', value: '-capacity' },
]

const formDialog = ref(false)
const formRef = ref(null)
const editingHall = ref(null)
const form = reactive({
  number: 1,
  name: '',
  capacity: 30,
})

const deleteDialog = ref(false)
const hallToDelete = ref(null)

const rules = {
  required: (v) => (v !== null && v !== undefined && String(v).trim() !== '') || 'Обязательное поле',
  max150: (v) => !v || String(v).length <= 150 || 'Не более 150 символов',
  positiveInt: (v) => {
    const num = Number(v)
    return (Number.isInteger(num) && num >= 1) || 'Укажите целое число не меньше 1'
  },
}

function normalizeList(data) {
  return Array.isArray(data) ? data : data?.results || []
}

// Процент заполненности зала закреплёнными читателями относительно вместимости.
function occupancyPercent(hall) {
  if (!hall.capacity || hall.capacity <= 0) return 0
  return Math.round((hall.current_readers_count / hall.capacity) * 100)
}

function occupancyColor(hall) {
  const pct = occupancyPercent(hall)
  if (pct >= 90) return 'error'
  if (pct >= 70) return 'warning'
  return 'success'
}

// Загружает список залов с серверным поиском по названию и сортировкой.
async function fetchHalls() {
  loading.value = true
  try {
    const params = {}
    if (search.value && search.value.trim()) params.search = search.value.trim()
    if (ordering.value) params.ordering = ordering.value
    const { data } = await getHalls(params)
    halls.value = normalizeList(data)
  } catch (err) {
    notify.error(err)
  } finally {
    loading.value = false
  }
}

let debounceTimer = null
watch(search, () => {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchHalls, 350)
})
watch(ordering, fetchHalls)

function openCreateDialog() {
  editingHall.value = null
  const maxNum = halls.value.reduce((max, h) => Math.max(max, Number(h.number) || 0), 0)
  form.number = maxNum + 1
  form.name = ''
  form.capacity = 30
  formDialog.value = true
}

function openEditDialog(hall) {
  editingHall.value = hall
  form.number = hall.number
  form.name = hall.name
  form.capacity = hall.capacity
  formDialog.value = true
}

function closeFormDialog() {
  formDialog.value = false
  editingHall.value = null
}

// Сохранение нового или отредактированного читального зала.
async function saveHall() {
  const { valid } = await formRef.value.validate()
  if (!valid) return

  saving.value = true
  const payload = {
    number: Number(form.number),
    name: form.name.trim(),
    capacity: Number(form.capacity),
  }
  try {
    if (editingHall.value) {
      await updateHall(editingHall.value.id, payload)
      notify.success('Данные читального зала обновлены')
    } else {
      await createHall(payload)
      notify.success('Читальный зал добавлен')
    }
    closeFormDialog()
    await fetchHalls()
  } catch (err) {
    notify.error(err)
  } finally {
    saving.value = false
  }
}

function openDeleteDialog(hall) {
  hallToDelete.value = hall
  deleteDialog.value = true
}

// Удаление зала (при наличии закреплённых читателей или фонда сервер вернёт ошибку).
async function confirmDelete() {
  if (!hallToDelete.value) return
  deleting.value = true
  try {
    await deleteHall(hallToDelete.value.id)
    notify.success(`Зал №${hallToDelete.value.number} удалён`)
    deleteDialog.value = false
    hallToDelete.value = null
    await fetchHalls()
  } catch (err) {
    notify.error(err)
  } finally {
    deleting.value = false
  }
}

onMounted(fetchHalls)
onBeforeUnmount(() => clearTimeout(debounceTimer))
</script>

<style scoped>
.hall-link:hover {
  text-decoration: underline !important;
}
</style>
