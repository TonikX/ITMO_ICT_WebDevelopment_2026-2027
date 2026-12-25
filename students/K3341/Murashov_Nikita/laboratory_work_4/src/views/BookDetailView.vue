<!--
  Карточка издания (/books/:id): метаданные, распределение по читальным залам и учёт физических экземпляров.
  Эндпоинты: GET /api/books/{id}/halls/, PATCH /api/books/{id}/, GET /api/copies/?book=, POST /api/copies/receive/,
  POST /api/copies/{id}/transfer/, POST /api/copies/{id}/write-off/, GET /api/movements/?copy=.
-->
<template>
  <div>
    <!-- Навигация назад -->
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-4">
      <v-btn
        to="/books"
        variant="text"
        prepend-icon="mdi-arrow-left"
        class="px-2"
      >
        Назад к каталогу книг
      </v-btn>

      <div v-if="auth.isLibrarian && book" class="d-flex flex-wrap ga-2">
        <v-btn
          variant="outlined"
          color="secondary"
          prepend-icon="mdi-pencil-outline"
          @click="openEditDialog"
        >
          Редактировать издание / сменить шифр
        </v-btn>
        <v-btn
          color="primary"
          prepend-icon="mdi-plus-box-outline"
          @click="openReceiveDialog"
        >
          Принять новый экземпляр
        </v-btn>
      </div>
    </div>

    <v-progress-linear v-if="loading && !book" indeterminate color="primary" class="mb-4" />

    <v-alert v-if="!loading && !book" type="error" variant="tonal" class="mb-4">
      Издание не найдено или недоступно.
    </v-alert>

    <template v-if="book">
      <!-- Карточка метаданных издания -->
      <v-card class="mb-5" variant="outlined">
        <v-card-text class="pa-5">
          <div class="d-flex flex-wrap align-start justify-space-between ga-3 mb-4">
            <div>
              <div class="d-flex flex-wrap align-center ga-2 mb-2">
                <v-chip color="primary" variant="tonal" size="small" prepend-icon="mdi-barcode">
                  Шифр: {{ book.cipher }}
                </v-chip>
                <v-chip variant="outlined" size="small" prepend-icon="mdi-tag-outline">
                  {{ book.section }}
                </v-chip>
              </div>
              <h1 class="text-h5 font-weight-bold mb-1">{{ book.title }}</h1>
              <div class="text-subtitle-1 text-medium-emphasis">{{ book.author }}</div>
            </div>

            <v-sheet
              rounded="lg"
              color="grey-lighten-4"
              border
              class="px-4 py-3 text-center"
              min-width="150"
            >
              <div class="text-h5 font-weight-bold text-primary">
                {{ book.total_active_copies }}
              </div>
              <div class="text-caption text-medium-emphasis">Активных экземпляров</div>
            </v-sheet>
          </div>

          <v-divider class="mb-4" />

          <v-row dense>
            <v-col cols="12" sm="4">
              <div class="text-caption text-medium-emphasis">Издательство</div>
              <div class="text-body-1 font-weight-medium">{{ book.publisher }}</div>
            </v-col>
            <v-col cols="6" sm="4">
              <div class="text-caption text-medium-emphasis">Год издания</div>
              <div class="text-body-1 font-weight-medium">{{ book.year }}</div>
            </v-col>
            <v-col cols="6" sm="4">
              <div class="text-caption text-medium-emphasis">Раздел каталога</div>
              <div class="text-body-1 font-weight-medium">{{ book.section }}</div>
            </v-col>
          </v-row>
        </v-card-text>
      </v-card>

      <!-- Распределение по читальным залам -->
      <v-card class="mb-5" variant="outlined">
        <v-card-title class="d-flex align-center ga-2">
          <v-icon color="primary">mdi-domain</v-icon>
          <span>Распределение по читальным залам</span>
        </v-card-title>
        <v-divider />

        <v-card-text v-if="hallsDistribution.length === 0">
          <v-alert type="info" variant="tonal" density="compact" class="mb-0">
            В читальных залах сейчас нет активных экземпляров данного издания.
          </v-alert>
        </v-card-text>

        <v-table v-else density="comfortable">
          <thead>
            <tr>
              <th>Читальный зал</th>
              <th class="text-center">Всего экземпляров</th>
              <th class="text-center">Доступно к выдаче</th>
              <th class="text-right">Переход</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="hall in hallsDistribution" :key="hall.hall_id">
              <td>
                <router-link
                  :to="`/halls/${hall.hall_id}`"
                  class="text-primary font-weight-medium text-decoration-none detail-link"
                >
                  Зал №{{ hall.hall_number }} — {{ hall.hall_name }}
                </router-link>
              </td>
              <td class="text-center">
                <v-chip size="small" color="primary" variant="tonal">
                  {{ hall.copies_count }}
                </v-chip>
              </td>
              <td class="text-center">
                <v-chip
                  size="small"
                  :color="hall.available_count > 0 ? 'success' : 'warning'"
                  variant="flat"
                >
                  {{ hall.available_count }}
                </v-chip>
              </td>
              <td class="text-right">
                <v-btn
                  :to="`/halls/${hall.hall_id}`"
                  size="small"
                  variant="text"
                  color="primary"
                  append-icon="mdi-arrow-right"
                >
                  Открыть зал
                </v-btn>
              </td>
            </tr>
          </tbody>
        </v-table>
      </v-card>

      <!-- Физические экземпляры -->
      <v-card variant="outlined">
        <v-card-title class="d-flex flex-wrap align-center justify-space-between ga-2">
          <div class="d-flex align-center ga-2">
            <v-icon color="primary">mdi-bookshelf</v-icon>
            <span>Физические экземпляры ({{ copies.length }})</span>
          </div>
          <v-btn
            v-if="auth.isLibrarian"
            size="small"
            color="primary"
            variant="tonal"
            prepend-icon="mdi-plus"
            @click="openReceiveDialog"
          >
            Принять экземпляр
          </v-btn>
        </v-card-title>
        <v-divider />

        <v-data-table
          :headers="copyHeaders"
          :items="copies"
          :loading="loadingCopies"
          item-value="id"
          hover
          no-data-text="Физические экземпляры отсутствуют"
          loading-text="Загрузка экземпляров..."
          items-per-page-text="Записей на странице:"
        >
          <template #item.inventory_number="{ item }">
            <span class="font-weight-medium">{{ item.inventory_number }}</span>
          </template>

          <template #item.current_hall="{ item }">
            <router-link
              v-if="item.current_hall"
              :to="`/halls/${item.current_hall.id}`"
              class="text-primary text-decoration-none detail-link"
            >
              Зал №{{ item.current_hall.number }} — {{ item.current_hall.name }}
            </router-link>
            <span v-else class="text-medium-emphasis">—</span>
          </template>

          <template #item.status="{ item }">
            <v-chip
              size="small"
              :color="copyStatusMeta(item.status).color"
              variant="flat"
            >
              {{ copyStatusMeta(item.status).label }}
            </v-chip>
          </template>

          <template #item.created_at="{ item }">
            {{ formatDateTime(item.created_at) }}
          </template>

          <template #item.actions="{ item }">
            <div v-if="auth.isLibrarian" class="d-flex align-center justify-end ga-1">
              <v-btn
                v-if="item.status === 'in_hall'"
                size="small"
                variant="tonal"
                color="secondary"
                prepend-icon="mdi-swap-horizontal"
                @click="openTransferDialog(item)"
              >
                Перевести в зал
              </v-btn>
              <v-btn
                v-if="item.status === 'in_hall'"
                size="small"
                variant="tonal"
                color="error"
                prepend-icon="mdi-archive-remove-outline"
                @click="openWriteOffDialog(item)"
              >
                Списать
              </v-btn>
              <v-btn
                icon="mdi-history"
                size="small"
                variant="text"
                color="primary"
                title="История движений экземпляра"
                @click="openMovementsDialog(item)"
              />
            </div>
            <span v-else class="text-medium-emphasis">—</span>
          </template>
        </v-data-table>
      </v-card>
    </template>

    <!-- Диалог редактирования издания / смены шифра -->
    <v-dialog v-model="editDialog" max-width="620" persistent>
      <v-card>
        <v-card-title class="d-flex align-center justify-space-between">
          <span>Редактировать издание / сменить шифр</span>
          <v-btn icon="mdi-close" variant="text" size="small" @click="editDialog = false" />
        </v-card-title>
        <v-divider />
        <v-form ref="editFormRef" @submit.prevent="submitEditBook">
          <v-card-text class="pt-4">
            <v-row dense>
              <v-col cols="12">
                <v-text-field
                  v-model.trim="editForm.title"
                  label="Название *"
                  variant="outlined"
                  density="comfortable"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12">
                <v-text-field
                  v-model.trim="editForm.author"
                  label="Автор(ы) *"
                  variant="outlined"
                  density="comfortable"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="8">
                <v-text-field
                  v-model.trim="editForm.publisher"
                  label="Издательство *"
                  variant="outlined"
                  density="comfortable"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="4">
                <v-text-field
                  v-model.number="editForm.year"
                  label="Год издания *"
                  type="number"
                  variant="outlined"
                  density="comfortable"
                  :rules="[rules.required, rules.validYear]"
                />
              </v-col>
              <v-col cols="12" sm="6">
                <v-text-field
                  v-model.trim="editForm.section"
                  label="Раздел *"
                  variant="outlined"
                  density="comfortable"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="6">
                <v-text-field
                  v-model.trim="editForm.cipher"
                  label="Шифр книги *"
                  variant="outlined"
                  density="comfortable"
                  :rules="[rules.required]"
                />
              </v-col>
            </v-row>
          </v-card-text>
          <v-divider />
          <v-card-actions class="pa-4">
            <v-spacer />
            <v-btn variant="text" :disabled="submittingEdit" @click="editDialog = false">
              Отмена
            </v-btn>
            <v-btn color="primary" variant="flat" type="submit" :loading="submittingEdit">
              Сохранить
            </v-btn>
          </v-card-actions>
        </v-form>
      </v-card>
    </v-dialog>

    <!-- Диалог приёма нового экземпляра -->
    <v-dialog v-model="receiveDialog" max-width="520" persistent>
      <v-card>
        <v-card-title class="d-flex align-center justify-space-between">
          <span>Принять новый экземпляр</span>
          <v-btn icon="mdi-close" variant="text" size="small" @click="receiveDialog = false" />
        </v-card-title>
        <v-divider />
        <v-form ref="receiveFormRef" @submit.prevent="submitReceiveCopy">
          <v-card-text class="pt-4">
            <v-text-field
              v-model.trim="receiveForm.inventory_number"
              label="Инвентарный номер *"
              hint="Уникальный инвентарный номер экземпляра (например, INV-2026-001)"
              persistent-hint
              variant="outlined"
              density="comfortable"
              class="mb-3"
              :rules="[rules.required]"
            />

            <v-select
              v-model="receiveForm.hall"
              :items="hallOptions"
              item-title="label"
              item-value="id"
              label="Читальный зал поступления *"
              variant="outlined"
              density="comfortable"
              class="mb-3"
              :loading="loadingHalls"
              :rules="[rules.required]"
            />

            <v-textarea
              v-model.trim="receiveForm.note"
              label="Комментарий"
              rows="2"
              variant="outlined"
              density="comfortable"
              counter="255"
              :rules="[rules.max255]"
            />
          </v-card-text>
          <v-divider />
          <v-card-actions class="pa-4">
            <v-spacer />
            <v-btn variant="text" :disabled="submittingCopy" @click="receiveDialog = false">
              Отмена
            </v-btn>
            <v-btn color="primary" variant="flat" type="submit" :loading="submittingCopy">
              Принять в фонд
            </v-btn>
          </v-card-actions>
        </v-form>
      </v-card>
    </v-dialog>

    <!-- Диалог перевода экземпляра в другой зал -->
    <v-dialog v-model="transferDialog" max-width="500" persistent>
      <v-card>
        <v-card-title class="d-flex align-center justify-space-between">
          <span>Перевести экземпляр в другой зал</span>
          <v-btn icon="mdi-close" variant="text" size="small" @click="transferDialog = false" />
        </v-card-title>
        <v-divider />
        <v-form ref="transferFormRef" @submit.prevent="submitTransferCopy">
          <v-card-text class="pt-4">
            <div class="text-body-2 mb-3">
              Экземпляр: <strong>{{ selectedCopy?.inventory_number }}</strong><br />
              Текущий зал:
              <strong>
                {{
                  selectedCopy?.current_hall
                    ? `Зал №${selectedCopy.current_hall.number} — ${selectedCopy.current_hall.name}`
                    : '—'
                }}
              </strong>
            </div>

            <v-select
              v-model="transferForm.to_hall"
              :items="transferHallOptions"
              item-title="label"
              item-value="id"
              label="Целевой читальный зал *"
              variant="outlined"
              density="comfortable"
              class="mb-3"
              :loading="loadingHalls"
              no-data-text="Нет других доступных залов"
              :rules="[rules.required]"
            />

            <v-textarea
              v-model.trim="transferForm.note"
              label="Причина / комментарий"
              rows="2"
              variant="outlined"
              density="comfortable"
              counter="255"
              :rules="[rules.max255]"
            />
          </v-card-text>
          <v-divider />
          <v-card-actions class="pa-4">
            <v-spacer />
            <v-btn variant="text" :disabled="submittingCopy" @click="transferDialog = false">
              Отмена
            </v-btn>
            <v-btn
              color="primary"
              variant="flat"
              type="submit"
              :loading="submittingCopy"
              :disabled="transferHallOptions.length === 0"
            >
              Перевести
            </v-btn>
          </v-card-actions>
        </v-form>
      </v-card>
    </v-dialog>

    <!-- Диалог списания экземпляра -->
    <v-dialog v-model="writeOffDialog" max-width="480" persistent>
      <v-card>
        <v-card-title class="d-flex align-center justify-space-between">
          <span>Списать экземпляр</span>
          <v-btn icon="mdi-close" variant="text" size="small" @click="writeOffDialog = false" />
        </v-card-title>
        <v-divider />
        <v-form ref="writeOffFormRef" @submit.prevent="submitWriteOffCopy">
          <v-card-text class="pt-4">
            <v-alert type="warning" variant="tonal" density="compact" class="mb-4">
              Экземпляр <strong>{{ selectedCopy?.inventory_number }}</strong> будет списан из фонда
              библиотеки. Операция необратима и фиксируется в журнале движений.
            </v-alert>

            <v-textarea
              v-model.trim="writeOffForm.note"
              label="Причина списания"
              placeholder="Например: ветхость, физический износ"
              rows="2"
              variant="outlined"
              density="comfortable"
              counter="255"
              :rules="[rules.max255]"
            />
          </v-card-text>
          <v-divider />
          <v-card-actions class="pa-4">
            <v-spacer />
            <v-btn variant="text" :disabled="submittingCopy" @click="writeOffDialog = false">
              Отмена
            </v-btn>
            <v-btn color="error" variant="flat" type="submit" :loading="submittingCopy">
              Списать экземпляр
            </v-btn>
          </v-card-actions>
        </v-form>
      </v-card>
    </v-dialog>

    <!-- Диалог истории движений экземпляра (для библиотекаря) -->
    <v-dialog v-model="movementsDialog" max-width="680">
      <v-card>
        <v-card-title class="d-flex align-center justify-space-between">
          <span>История движений: {{ selectedCopy?.inventory_number }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" @click="movementsDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text>
          <v-progress-linear v-if="loadingMovements" indeterminate color="primary" class="mb-3" />

          <v-alert
            v-else-if="movements.length === 0"
            type="info"
            variant="tonal"
            density="compact"
          >
            Записи о движениях отсутствуют.
          </v-alert>

          <v-table v-else density="compact">
            <thead>
              <tr>
                <th>Дата и время</th>
                <th>Операция</th>
                <th>Маршрут</th>
                <th>Комментарий</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="m in movements" :key="m.id">
                <td class="text-no-wrap">{{ formatDateTime(m.moved_at) }}</td>
                <td>
                  <v-chip
                    size="x-small"
                    :color="movementTypeMeta(m.movement_type).color"
                    variant="flat"
                  >
                    {{ movementTypeMeta(m.movement_type).label }}
                  </v-chip>
                </td>
                <td class="text-no-wrap">
                  {{ formatMovementRoute(m) }}
                </td>
                <td>{{ m.note || '—' }}</td>
              </tr>
            </tbody>
          </v-table>
        </v-card-text>
        <v-divider />
        <v-card-actions class="pa-3">
          <v-spacer />
          <v-btn variant="text" @click="movementsDialog = false">Закрыть</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useNotifyStore } from '../stores/notify'
import {
  getBookHalls,
  getCopies,
  getHalls,
  getMovements,
  receiveCopy,
  transferCopy,
  updateBook,
  writeOffCopy,
} from '../api/library'

const route = useRoute()
const auth = useAuthStore()
const notify = useNotifyStore()

const bookId = computed(() => Number(route.params.id))

const book = ref(null)
const hallsDistribution = ref([])
const copies = ref([])
const allHalls = ref([])

const loading = ref(false)
const loadingCopies = ref(false)
const loadingHalls = ref(false)
const submittingEdit = ref(false)
const submittingCopy = ref(false)

const editDialog = ref(false)
const editFormRef = ref(null)
const editForm = reactive({
  title: '',
  author: '',
  publisher: '',
  year: new Date().getFullYear(),
  section: '',
  cipher: '',
})

const receiveDialog = ref(false)
const receiveFormRef = ref(null)
const receiveForm = reactive({
  inventory_number: '',
  hall: null,
  note: '',
})

const selectedCopy = ref(null)

const transferDialog = ref(false)
const transferFormRef = ref(null)
const transferForm = reactive({
  to_hall: null,
  note: '',
})

const writeOffDialog = ref(false)
const writeOffFormRef = ref(null)
const writeOffForm = reactive({
  note: '',
})

const movementsDialog = ref(false)
const loadingMovements = ref(false)
const movements = ref([])

const copyHeaders = computed(() => {
  const cols = [
    { title: 'Инвентарный номер', key: 'inventory_number' },
    { title: 'Текущий зал', key: 'current_hall', sortable: false },
    { title: 'Статус', key: 'status' },
    { title: 'Дата добавления', key: 'created_at' },
  ]
  if (auth.isLibrarian) {
    cols.push({ title: 'Действия', key: 'actions', align: 'end', sortable: false })
  }
  return cols
})

const hallOptions = computed(() =>
  allHalls.value.map((h) => ({
    id: h.id,
    label: `Зал №${h.number} — ${h.name}`,
  }))
)

// Исключаем текущий зал экземпляра из списка целевых залов при переводе.
const transferHallOptions = computed(() => {
  const currentId = selectedCopy.value?.current_hall?.id
  return hallOptions.value.filter((h) => h.id !== currentId)
})

const rules = {
  required: (v) => (v !== null && v !== undefined && String(v).trim() !== '') || 'Обязательное поле',
  max255: (v) => !v || String(v).length <= 255 || 'Не более 255 символов',
  validYear: (v) => {
    const num = Number(v)
    return (Number.isInteger(num) && num >= 1400 && num <= 2100) || 'Укажите корректный год (1400–2100)'
  },
}

function normalizeList(data) {
  return Array.isArray(data) ? data : data?.results || []
}

function copyStatusMeta(status) {
  switch (status) {
    case 'in_hall':
      return { label: 'В зале', color: 'success' }
    case 'on_loan':
      return { label: 'На руках', color: 'warning' }
    case 'written_off':
      return { label: 'Списан', color: 'grey' }
    default:
      return { label: status || '—', color: 'default' }
  }
}

function movementTypeMeta(type) {
  switch (type) {
    case 'RECEIPT':
      return { label: 'Поступление', color: 'success' }
    case 'TRANSFER':
      return { label: 'Перевод', color: 'info' }
    case 'WRITE_OFF':
      return { label: 'Списание', color: 'error' }
    default:
      return { label: type || '—', color: 'default' }
  }
}

function formatMovementRoute(m) {
  if (m.movement_type === 'RECEIPT') return `→ Зал №${m.to_hall_number}`
  if (m.movement_type === 'WRITE_OFF') return `Зал №${m.from_hall_number} → Списан`
  return `Зал №${m.from_hall_number} → Зал №${m.to_hall_number}`
}

function formatDateTime(iso) {
  if (!iso) return '—'
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return iso
  return new Intl.DateTimeFormat('ru-RU', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(date)
}

// Загружает библиографические данные издания вместе с распределением по залам (M:N).
async function fetchBookDetails() {
  loading.value = true
  try {
    const { data } = await getBookHalls(bookId.value)
    book.value = data
    hallsDistribution.value = Array.isArray(data.halls) ? data.halls : []
  } catch (err) {
    notify.error(err)
  } finally {
    loading.value = false
  }
}

// Загружает физические экземпляры выбранного издания.
async function fetchCopies() {
  loadingCopies.value = true
  try {
    const { data } = await getCopies({ book: bookId.value })
    copies.value = normalizeList(data)
  } catch (err) {
    notify.error(err)
  } finally {
    loadingCopies.value = false
  }
}

// Справочник залов подгружается лениво — только при открытии диалогов приёма или перевода.
async function ensureHallsLoaded() {
  if (allHalls.value.length > 0) return
  loadingHalls.value = true
  try {
    const { data } = await getHalls({ ordering: 'number' })
    allHalls.value = normalizeList(data)
  } catch (err) {
    notify.error(err)
  } finally {
    loadingHalls.value = false
  }
}

async function reloadAll() {
  await Promise.all([fetchBookDetails(), fetchCopies()])
}

function openEditDialog() {
  if (!book.value) return
  editForm.title = book.value.title
  editForm.author = book.value.author
  editForm.publisher = book.value.publisher
  editForm.year = book.value.year
  editForm.section = book.value.section
  editForm.cipher = book.value.cipher
  editDialog.value = true
}

async function submitEditBook() {
  const { valid } = await editFormRef.value.validate()
  if (!valid) return
  submittingEdit.value = true
  try {
    await updateBook(bookId.value, {
      title: editForm.title.trim(),
      author: editForm.author.trim(),
      publisher: editForm.publisher.trim(),
      year: Number(editForm.year),
      section: editForm.section.trim(),
      cipher: editForm.cipher.trim(),
    })
    notify.success('Данные издания сохранены')
    editDialog.value = false
    await fetchBookDetails()
  } catch (err) {
    notify.error(err)
  } finally {
    submittingEdit.value = false
  }
}

async function openReceiveDialog() {
  receiveForm.inventory_number = ''
  receiveForm.hall = null
  receiveForm.note = ''
  receiveDialog.value = true
  await ensureHallsLoaded()
}

// Приём нового физического экземпляра в выбранный зал с последующим обновлением сводки.
async function submitReceiveCopy() {
  const { valid } = await receiveFormRef.value.validate()
  if (!valid) return
  submittingCopy.value = true
  try {
    await receiveCopy({
      book: bookId.value,
      inventory_number: receiveForm.inventory_number.trim(),
      hall: receiveForm.hall,
      note: receiveForm.note.trim(),
    })
    notify.success(`Экземпляр ${receiveForm.inventory_number.trim()} принят в фонд`)
    receiveDialog.value = false
    await reloadAll()
  } catch (err) {
    notify.error(err)
  } finally {
    submittingCopy.value = false
  }
}

async function openTransferDialog(copy) {
  selectedCopy.value = copy
  transferForm.to_hall = null
  transferForm.note = ''
  transferDialog.value = true
  await ensureHallsLoaded()
}

// Перевод экземпляра со статусом in_hall в другой читальный зал.
async function submitTransferCopy() {
  const { valid } = await transferFormRef.value.validate()
  if (!valid || !selectedCopy.value) return
  submittingCopy.value = true
  try {
    await transferCopy(selectedCopy.value.id, {
      to_hall: transferForm.to_hall,
      note: transferForm.note.trim(),
    })
    notify.success(`Экземпляр ${selectedCopy.value.inventory_number} переведён в выбранный зал`)
    transferDialog.value = false
    await reloadAll()
  } catch (err) {
    notify.error(err)
  } finally {
    submittingCopy.value = false
  }
}

function openWriteOffDialog(copy) {
  selectedCopy.value = copy
  writeOffForm.note = ''
  writeOffDialog.value = true
}

// Списание экземпляра из фонда (операция фиксируется в журнале StockMovement).
async function submitWriteOffCopy() {
  const { valid } = await writeOffFormRef.value.validate()
  if (!valid || !selectedCopy.value) return
  submittingCopy.value = true
  try {
    await writeOffCopy(selectedCopy.value.id, {
      note: writeOffForm.note.trim(),
    })
    notify.success(`Экземпляр ${selectedCopy.value.inventory_number} списан`)
    writeOffDialog.value = false
    await reloadAll()
  } catch (err) {
    notify.error(err)
  } finally {
    submittingCopy.value = false
  }
}

// Журнал движений конкретного экземпляра (доступен только библиотекарю).
async function openMovementsDialog(copy) {
  selectedCopy.value = copy
  movements.value = []
  movementsDialog.value = true
  loadingMovements.value = true
  try {
    const { data } = await getMovements({ copy: copy.id })
    movements.value = normalizeList(data)
  } catch (err) {
    notify.error(err)
  } finally {
    loadingMovements.value = false
  }
}

watch(bookId, () => {
  if (!Number.isNaN(bookId.value)) {
    reloadAll()
  }
})

onMounted(reloadAll)
</script>

<style scoped>
.detail-link:hover {
  text-decoration: underline !important;
}
</style>
