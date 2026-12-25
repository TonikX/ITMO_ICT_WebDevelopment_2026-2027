<!-- Экран выдачи и возврата книг: библиотекарь управляет всеми выдачами, читатель просматривает только свои.
     Использует /api/loans/ (issue, return, mark-lost), /api/readers/ и /api/copies/. -->
<template>
  <div>
    <!-- Заголовок -->
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-4">
      <div>
        <h1 class="text-h5 font-weight-bold">
          {{ auth.isLibrarian ? 'Выдача и возврат книг' : 'Мои выдачи' }}
        </h1>
        <div class="text-body-2 text-medium-emphasis">
          <template v-if="auth.isLibrarian">
            Всего записей: {{ loans.length }} · На руках: {{ statusCounts.open }} · Просрочено:
            <span :class="statusCounts.overdue > 0 ? 'text-error font-weight-medium' : ''">
              {{ statusCounts.overdue }}
            </span>
          </template>
          <template v-else>
            Ваши текущие и закрытые выдачи библиотечного фонда
          </template>
        </div>
      </div>

      <div class="d-flex ga-2">
        <v-btn
          variant="tonal"
          prepend-icon="mdi-refresh"
          :loading="loading"
          @click="refreshAll"
        >
          Обновить
        </v-btn>
        <v-btn
          v-if="auth.isLibrarian"
          color="primary"
          prepend-icon="mdi-book-plus-outline"
          @click="openIssueDialog"
        >
          Выдать книгу
        </v-btn>
      </div>
    </div>

    <!-- Фильтры и поиск -->
    <v-card class="mb-4" variant="outlined">
      <v-card-text>
        <v-row dense align="center">
          <v-col cols="12" lg="8">
            <v-chip-group v-model="statusFilter" mandatory selected-class="text-primary">
              <v-chip value="all" variant="tonal" filter>
                Все ({{ loans.length }})
              </v-chip>
              <v-chip value="open" color="info" variant="tonal" filter>
                Открытые ({{ statusCounts.open }})
              </v-chip>
              <v-chip value="overdue" color="error" variant="tonal" filter>
                Просроченные &gt; 1 мес. ({{ statusCounts.overdue }})
              </v-chip>
              <v-chip value="returned" color="success" variant="tonal" filter>
                Возвращены ({{ statusCounts.returned }})
              </v-chip>
              <v-chip value="lost" color="grey-darken-2" variant="tonal" filter>
                Утрачены ({{ statusCounts.lost }})
              </v-chip>
            </v-chip-group>
          </v-col>

          <v-col cols="12" lg="4">
            <v-text-field
              v-model="searchQuery"
              :label="auth.isLibrarian ? 'Поиск по книге, читателю, билету, инв. №' : 'Поиск по книге или инв. №'"
              prepend-inner-icon="mdi-magnify"
              variant="outlined"
              density="compact"
              clearable
              hide-details
            />
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>

    <!-- Таблица выдач -->
    <v-card variant="outlined">
      <v-data-table
        :headers="headers"
        :items="filteredLoans"
        :loading="loading"
        :items-per-page="15"
        density="compact"
        no-data-text="Записи о выдачах не найдены"
        loading-text="Загрузка журнала выдач..."
        hover
      >
        <template #item.book_title="{ item }">
          <router-link
            :to="`/books/${item.book_id}`"
            class="text-decoration-none font-weight-medium text-primary"
          >
            {{ item.book_title }}
          </router-link>
          <div class="text-caption text-medium-emphasis">Шифр: {{ item.book_cipher }}</div>
        </template>

        <template #item.inventory_number="{ item }">
          <v-chip size="small" variant="outlined">{{ item.inventory_number }}</v-chip>
        </template>

        <template #item.reader_name="{ item }">
          <div class="font-weight-medium">{{ item.reader_name }}</div>
          <div class="text-caption text-medium-emphasis">Билет: {{ item.ticket_number }}</div>
        </template>

        <template #item.hall_number="{ item }">
          Зал №{{ item.hall_number }}
        </template>

        <template #item.issued_at="{ item }">
          <div>{{ formatDateTime(item.issued_at) }}</div>
          <div v-if="item.is_open && isOverdue(item)" class="text-caption text-error font-weight-medium">
            На руках {{ daysSince(item.issued_at) }} дн.
          </div>
        </template>

        <template #item.closed_at="{ item }">
          {{ item.closed_at ? formatDateTime(item.closed_at) : '—' }}
        </template>

        <template #item.status="{ item }">
          <v-chip
            v-if="item.is_open && isOverdue(item)"
            color="error"
            size="small"
            variant="flat"
            prepend-icon="mdi-alert-circle-outline"
          >
            Просрочена (&gt; 1 мес.)
          </v-chip>
          <v-chip
            v-else-if="item.is_open"
            color="info"
            size="small"
            variant="tonal"
            prepend-icon="mdi-book-open-page-variant-outline"
          >
            На руках
          </v-chip>
          <v-chip
            v-else-if="item.close_reason === 'RETURNED'"
            color="success"
            size="small"
            variant="tonal"
            prepend-icon="mdi-check-circle-outline"
          >
            Возвращена
          </v-chip>
          <v-chip
            v-else-if="item.close_reason === 'LOST'"
            color="error"
            size="small"
            variant="outlined"
            prepend-icon="mdi-book-remove-outline"
          >
            Утрачена
          </v-chip>
          <v-chip v-else size="small" variant="tonal">Закрыта</v-chip>
        </template>

        <template #item.actions="{ item }">
          <div v-if="auth.isLibrarian && item.is_open" class="d-flex flex-nowrap justify-end ga-1">
            <v-btn
              size="x-small"
              color="success"
              variant="tonal"
              prepend-icon="mdi-keyboard-return"
              @click="openReturnDialog(item)"
            >
              Вернуть
            </v-btn>
            <v-btn
              size="x-small"
              color="error"
              variant="tonal"
              prepend-icon="mdi-book-remove-outline"
              @click="openLostDialog(item)"
            >
              Утрата
            </v-btn>
          </div>
          <span v-else class="text-caption text-medium-emphasis">—</span>
        </template>
      </v-data-table>
    </v-card>

    <!-- Диалог: Выдать книгу (только библиотекарь) -->
    <v-dialog v-model="issueDialog" max-width="620" persistent>
      <v-card>
        <v-card-title>Выдать книгу читателю</v-card-title>
        <v-divider />

        <v-card-text>
          <v-form ref="issueFormRef" @submit.prevent="submitIssue">
            <v-autocomplete
              v-model="issueForm.reader"
              :items="activeReaderItems"
              item-title="title"
              item-value="value"
              label="Активный читатель *"
              placeholder="Начните вводить ФИО или номер билета"
              variant="outlined"
              density="compact"
              :loading="refsLoading"
              :rules="[rules.required]"
              class="mb-3"
              no-data-text="Нет активных читателей"
            >
              <template #item="{ props, item }">
                <v-list-item v-bind="props" :title="item.raw.title" :subtitle="item.raw.subtitle" />
              </template>
            </v-autocomplete>

            <v-alert
              v-if="selectedIssueReader"
              type="info"
              variant="tonal"
              density="compact"
              class="mb-3"
            >
              <template v-if="selectedIssueReader.current_hall">
                Читатель закреплён за залом
                <strong>
                  №{{ selectedIssueReader.current_hall.number }} — {{ selectedIssueReader.current_hall.name }}
                </strong>.
                Доступно свободных экземпляров в этом зале: <strong>{{ copiesInReaderHallCount }}</strong>.
              </template>
              <template v-else>
                У выбранного читателя не назначен читальный зал.
              </template>
            </v-alert>

            <v-switch
              v-if="selectedIssueReader?.current_hall"
              v-model="onlyReaderHallCopies"
              label="Показывать только экземпляры из зала читателя"
              color="primary"
              density="compact"
              hide-details
              class="mb-3"
            />

            <v-autocomplete
              v-model="issueForm.copy"
              :items="availableCopyItems"
              item-title="title"
              item-value="value"
              label="Свободный экземпляр (в зале) *"
              placeholder="Выберите книгу по названию, шифру или инв. №"
              variant="outlined"
              density="compact"
              :loading="refsLoading"
              :rules="[rules.required]"
              no-data-text="Нет доступных экземпляров в выбранном зале"
            >
              <template #item="{ props, item }">
                <v-list-item v-bind="props" :title="item.raw.title" :subtitle="item.raw.subtitle">
                  <template #append>
                    <v-chip
                      size="x-small"
                      :color="item.raw.matchesReaderHall ? 'success' : 'warning'"
                      variant="tonal"
                    >
                      {{ item.raw.hallLabel }}
                    </v-chip>
                  </template>
                </v-list-item>
              </template>
            </v-autocomplete>

            <v-alert
              v-if="selectedCopyMismatchHall"
              type="warning"
              variant="tonal"
              density="compact"
              class="mt-2"
            >
              Выбранный экземпляр находится в другом зале (Зал №{{ selectedCopyMismatchHall.copyHall }}),
              а читатель закреплён за Залом №{{ selectedCopyMismatchHall.readerHall }}.
              Сервер отклонит выдачу из чужого зала — переведите экземпляр или читателя.
            </v-alert>
          </v-form>
        </v-card-text>

        <v-divider />
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" :disabled="submitting" @click="issueDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="submitting" @click="submitIssue">Оформить выдачу</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог: Подтверждение возврата -->
    <v-dialog v-model="returnDialog" max-width="460" persistent>
      <v-card v-if="selectedLoan">
        <v-card-title>Оформить возврат книги?</v-card-title>
        <v-card-text>
          <p class="text-body-2 mb-2">
            Книга: <strong>{{ selectedLoan.book_title }}</strong><br>
            Инвентарный номер: <strong>{{ selectedLoan.inventory_number }}</strong><br>
            Читатель: <strong>{{ selectedLoan.reader_name }}</strong> ({{ selectedLoan.ticket_number }})
          </p>
          <v-alert type="success" variant="tonal" density="compact">
            Выдача будет закрыта со статусом «Возвращена», экземпляр снова станет доступен в зале №{{ selectedLoan.hall_number }}.
          </v-alert>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" :disabled="submitting" @click="returnDialog = false">Отмена</v-btn>
          <v-btn color="success" :loading="submitting" @click="submitReturn">Подтвердить возврат</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог: Зафиксировать утрату -->
    <v-dialog v-model="lostDialog" max-width="500" persistent>
      <v-card v-if="selectedLoan">
        <v-card-title class="d-flex align-center ga-2 text-error">
          <v-icon color="error">mdi-book-remove-outline</v-icon>
          <span>Зафиксировать утрату книги</span>
        </v-card-title>
        <v-card-text>
          <p class="text-body-2 mb-3">
            Книга: <strong>{{ selectedLoan.book_title }}</strong> (инв. №{{ selectedLoan.inventory_number }})<br>
            Читатель: <strong>{{ selectedLoan.reader_name }}</strong> ({{ selectedLoan.ticket_number }})
          </p>

          <v-alert type="warning" variant="tonal" density="compact" class="mb-4">
            Внимание: выдача будет закрыта как «Утрачена», а физический экземпляр книги будет
            <strong>атомарно списан из фонда библиотеки</strong>. Это действие нельзя отменить.
          </v-alert>

          <v-textarea
            v-model.trim="lostNote"
            label="Примечание / причина утраты"
            placeholder="Например: Книга утеряна читателем, оформлен акт списания"
            variant="outlined"
            density="compact"
            rows="3"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" :disabled="submitting" @click="lostDialog = false">Отмена</v-btn>
          <v-btn color="error" :loading="submitting" @click="submitLost">Зафиксировать утрату</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useNotifyStore } from '../stores/notify'
import {
  getLoans,
  issueLoan,
  returnLoan,
  markLoanLost,
  getReaders,
  getCopies,
} from '../api/library'

const auth = useAuthStore()
const notify = useNotifyStore()

const loans = ref([])
const readers = ref([])
const copies = ref([])
const loading = ref(false)
const refsLoading = ref(false)
const submitting = ref(false)

const statusFilter = ref('all')
const searchQuery = ref('')

const issueDialog = ref(false)
const returnDialog = ref(false)
const lostDialog = ref(false)
const selectedLoan = ref(null)
const lostNote = ref('')

const issueFormRef = ref(null)
const issueForm = reactive({
  reader: null,
  copy: null,
})
const onlyReaderHallCopies = ref(true)

const rules = {
  required: (v) => (v !== null && v !== undefined && v !== '') || 'Обязательное поле',
}

const headers = computed(() => {
  const base = [
    { title: 'Книга', key: 'book_title', sortable: true },
    { title: 'Инв. №', key: 'inventory_number', sortable: true },
  ]
  if (auth.isLibrarian) {
    base.push({ title: 'Читатель', key: 'reader_name', sortable: true })
  }
  base.push(
    { title: 'Зал', key: 'hall_number', sortable: true },
    { title: 'Выдана', key: 'issued_at', sortable: true },
    { title: 'Закрыта', key: 'closed_at', sortable: true },
    { title: 'Статус', key: 'status', sortable: false },
  )
  if (auth.isLibrarian) {
    base.push({ title: 'Действия', key: 'actions', sortable: false, align: 'end' })
  }
  return base
})

function normalizeList(data) {
  return Array.isArray(data) ? data : data?.results || []
}

// Порог просрочки — ровно один календарный месяц назад (совпадает с правилом на сервере)
function getOneMonthAgoThreshold() {
  const now = new Date()
  const year = now.getMonth() === 0 ? now.getFullYear() - 1 : now.getFullYear()
  const month = now.getMonth() === 0 ? 11 : now.getMonth() - 1
  const lastDayOfTargetMonth = new Date(year, month + 1, 0).getDate()
  const day = Math.min(now.getDate(), lastDayOfTargetMonth)
  return new Date(year, month, day, 0, 0, 0, 0)
}

function isOverdue(loan) {
  if (!loan?.is_open || !loan.issued_at) return false
  const issuedDate = new Date(loan.issued_at)
  return issuedDate < getOneMonthAgoThreshold()
}

function daysSince(val) {
  if (!val) return 0
  const diffMs = Date.now() - new Date(val).getTime()
  return Math.max(0, Math.floor(diffMs / (1000 * 60 * 60 * 24)))
}

function formatDateTime(val) {
  if (!val) return '—'
  const date = new Date(val)
  if (Number.isNaN(date.getTime())) return val
  return date.toLocaleString('ru-RU', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

const statusCounts = computed(() => {
  let open = 0
  let overdue = 0
  let returned = 0
  let lost = 0
  for (const l of loans.value) {
    if (l.is_open) {
      open += 1
      if (isOverdue(l)) overdue += 1
    } else if (l.close_reason === 'RETURNED') {
      returned += 1
    } else if (l.close_reason === 'LOST') {
      lost += 1
    }
  }
  return { open, overdue, returned, lost }
})

const filteredLoans = computed(() => {
  const q = (searchQuery.value || '').trim().toLowerCase()
  return loans.value.filter((loan) => {
    if (statusFilter.value === 'open' && !loan.is_open) return false
    if (statusFilter.value === 'overdue' && !isOverdue(loan)) return false
    if (statusFilter.value === 'returned' && (loan.is_open || loan.close_reason !== 'RETURNED')) return false
    if (statusFilter.value === 'lost' && (loan.is_open || loan.close_reason !== 'LOST')) return false

    if (q) {
      const hay = [
        loan.book_title,
        loan.book_cipher,
        loan.inventory_number,
        loan.reader_name,
        loan.ticket_number,
        `зал ${loan.hall_number}`,
      ]
        .filter(Boolean)
        .join(' ')
        .toLowerCase()
      if (!hay.includes(q)) return false
    }
    return true
  })
})

const activeReaders = computed(() => readers.value.filter((r) => r.is_active))

const activeReaderItems = computed(() =>
  activeReaders.value.map((r) => ({
    value: r.id,
    title: `${r.ticket_number} — ${r.user_full_name || r.username}`,
    subtitle: r.current_hall
      ? `Зал №${r.current_hall.number} — ${r.current_hall.name}`
      : 'Зал не назначен',
  })),
)

const selectedIssueReader = computed(() =>
  activeReaders.value.find((r) => r.id === issueForm.reader) || null,
)

const availableCopies = computed(() => copies.value.filter((c) => c.status === 'in_hall'))

const copiesInReaderHallCount = computed(() => {
  const hallId = selectedIssueReader.value?.current_hall?.id
  if (!hallId) return 0
  return availableCopies.value.filter((c) => c.current_hall?.id === hallId).length
})

// Свободные экземпляры с приоритетом зала выбранного читателя (выдача допускается только из его зала)
const availableCopyItems = computed(() => {
  const readerHallId = selectedIssueReader.value?.current_hall?.id
  let list = availableCopies.value
  if (readerHallId && onlyReaderHallCopies.value) {
    list = list.filter((c) => c.current_hall?.id === readerHallId)
  }

  return [...list]
    .sort((a, b) => {
      if (readerHallId) {
        const aMatch = a.current_hall?.id === readerHallId ? 0 : 1
        const bMatch = b.current_hall?.id === readerHallId ? 0 : 1
        if (aMatch !== bMatch) return aMatch - bMatch
      }
      return (a.book_title || '').localeCompare(b.book_title || '', 'ru')
    })
    .map((c) => {
      const hallLabel = c.current_hall ? `Зал №${c.current_hall.number}` : 'Без зала'
      const matchesReaderHall = !readerHallId || c.current_hall?.id === readerHallId
      return {
        value: c.id,
        title: `${c.book_title} (${c.inventory_number})`,
        subtitle: `Шифр: ${c.book_cipher} · ${
          c.current_hall ? `Зал №${c.current_hall.number} — ${c.current_hall.name}` : 'Без зала'
        }`,
        hallLabel,
        matchesReaderHall,
      }
    })
})

const selectedCopyMismatchHall = computed(() => {
  const readerHall = selectedIssueReader.value?.current_hall
  if (!readerHall || !issueForm.copy) return null
  const copy = availableCopies.value.find((c) => c.id === issueForm.copy)
  if (!copy?.current_hall || copy.current_hall.id === readerHall.id) return null
  return {
    copyHall: copy.current_hall.number,
    readerHall: readerHall.number,
  }
})

watch(
  () => [issueForm.reader, onlyReaderHallCopies.value],
  () => {
    if (!issueForm.copy) return
    const stillAvailable = availableCopyItems.value.some((item) => item.value === issueForm.copy)
    if (!stillAvailable) {
      issueForm.copy = null
    }
  },
)

async function loadLoans() {
  loading.value = true
  try {
    const { data } = await getLoans()
    loans.value = normalizeList(data)
  } catch (err) {
    notify.error(err)
  } finally {
    loading.value = false
  }
}

// Справочники для диалога выдачи загружаются только библиотекарю
async function loadIssueRefs() {
  if (!auth.isLibrarian) return
  refsLoading.value = true
  try {
    const [readersRes, copiesRes] = await Promise.all([getReaders(), getCopies()])
    readers.value = normalizeList(readersRes.data)
    copies.value = normalizeList(copiesRes.data)
  } catch (err) {
    notify.error(err)
  } finally {
    refsLoading.value = false
  }
}

async function refreshAll() {
  await loadLoans()
  if (auth.isLibrarian) {
    await loadIssueRefs()
  }
}

async function openIssueDialog() {
  issueForm.reader = null
  issueForm.copy = null
  onlyReaderHallCopies.value = true
  issueDialog.value = true
  await loadIssueRefs()
}

function openReturnDialog(loan) {
  selectedLoan.value = loan
  returnDialog.value = true
}

function openLostDialog(loan) {
  selectedLoan.value = loan
  lostNote.value = ''
  lostDialog.value = true
}

// Оформление выдачи экземпляра читателю и синхронное обновление остатков
async function submitIssue() {
  const { valid } = await issueFormRef.value.validate()
  if (!valid) return

  submitting.value = true
  try {
    await issueLoan({ copy: issueForm.copy, reader: issueForm.reader })
    notify.success('Книга успешно выдана читателю')
    issueDialog.value = false
    await Promise.all([loadLoans(), loadIssueRefs()])
  } catch (err) {
    notify.error(err)
  } finally {
    submitting.value = false
  }
}

// Возврат книги (закрытие выдачи со статусом RETURNED)
async function submitReturn() {
  if (!selectedLoan.value) return
  submitting.value = true
  try {
    await returnLoan(selectedLoan.value.id)
    notify.success('Возврат книги оформлен')
    returnDialog.value = false
    await Promise.all([loadLoans(), loadIssueRefs()])
  } catch (err) {
    notify.error(err)
  } finally {
    submitting.value = false
  }
}

// Фиксация утраты (LOST): на сервере выдача закрывается и экземпляр списывается в одной транзакции
async function submitLost() {
  if (!selectedLoan.value) return
  submitting.value = true
  try {
    await markLoanLost(selectedLoan.value.id, { note: lostNote.value })
    notify.success('Утрата зафиксирована, экземпляр списан из фонда')
    lostDialog.value = false
    await Promise.all([loadLoans(), loadIssueRefs()])
  } catch (err) {
    notify.error(err)
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  await refreshAll()
})
</script>
