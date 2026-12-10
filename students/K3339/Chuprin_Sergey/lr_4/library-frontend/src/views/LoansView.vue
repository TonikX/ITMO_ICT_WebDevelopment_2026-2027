<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api'
import { getApiError } from '../utils/apiErrors'

// данные из бэкенда
const loans = ref([])
const readers = ref([])
const copies = ref([])
const books = ref([])
const readerHistory = ref([])
const copyHistory = ref([])

// поля формы выдачи
const selectedReader = ref(null)
const selectedCopy = ref(null)

// состояния интерфейса
const loading = ref(false)
const busy = ref(false)
const ready = ref(false)
const error = ref('')
const success = ref('')
const search = ref('')
const activeOnly = ref(false)

// загловки таблицы выадчи книг
const headers = [
  { title: 'ID', key: 'id' },
  { title: 'Читатель', key: 'readerName' },
  { title: 'Книга', key: 'bookName' },
  { title: 'Экземпляр', key: 'book_copy' },
  { title: 'Дата выдачи', key: 'issued_date' },
  { title: 'Дата возврата', key: 'return_date' },
  { title: 'Статус', key: 'status' },
  { title: 'Действия', key: 'actions', sortable: false },
]

async function loadData() {
  loading.value = true
  ready.value = false
  error.value = ''

  try {
    const [
      loansResponse,
      readersResponse,
      copiesResponse,
      booksResponse,
      readerHistoryResponse,
      copyHistoryResponse,
    ] = await Promise.all([
      api.get('api/loans/'),
      api.get('api/readers/'),
      api.get('api/book-copies/'),
      api.get('api/books/'),
      api.get('api/reader-room-history/'),
      api.get('api/book-copy-room-history/'),
    ])

    loans.value = loansResponse.data
    readers.value = readersResponse.data
    copies.value = copiesResponse.data
    books.value = booksResponse.data
    readerHistory.value = readerHistoryResponse.data
    copyHistory.value = copyHistoryResponse.data

    ready.value = true
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    loading.value = false
  }
}

// получение имени читателя
function getReaderName(readerId) {
  const reader = readers.value.find(
    item => item.id === readerId
  )

  return reader?.name ?? `Читатель #${readerId}`
}

// получение названия книги по ID экземпляра
function getBookName(copyId) {
  const copy = copies.value.find(
    item => item.id === copyId
  )

  const book = books.value.find(
    item => item.id === copy?.book
  )

  return book?.name ?? 'Неизвестная книга'
}

// читатели, которым можно выдать книгу
const availableReaders = computed(() => {
  return readers.value.filter(reader =>
    readerHistory.value.some(record =>
      record.reader === reader.id &&
      record.end_date === null
    )
  )
})

// экземпляры, доступные для выдачи
const availableCopies = computed(() => {
  return copies.value.filter(copy => {
    const isScrapped = copy.scrapped_at !== null

    const hasRoom = copyHistory.value.some(record =>
      record.book_copy === copy.id &&
      record.end_date === null
    )

    const isIssued = loans.value.some(loan =>
      loan.book_copy === copy.id &&
      loan.return_date === null
    )

    return !isScrapped && hasRoom && !isIssued
  })
})

// подписи для выпадающих списков (выбор читателя и конкретного экземпляра книги)
const readerOptions = computed(() => {
  return availableReaders.value.map(reader => ({
    id: reader.id,
    title: `${reader.name} (${reader.library_card_number})`,
  }))
})

const copyOptions = computed(() => {
  return availableCopies.value.map(copy => ({
    id: copy.id,
    title: `№${copy.id} — ${getBookName(copy.id)}`,
  }))
})

// количество активных выдач
const activeCount = computed(() => {
  return loans.value.filter(
    loan => loan.return_date === null
  ).length
})

// данные таблицы
const tableRows = computed(() => {
  let result = loans.value.map(loan => ({
    ...loan,
    readerName: getReaderName(loan.reader),
    bookName: getBookName(loan.book_copy),
    status: loan.return_date === null
      ? 'Выдана'
      : 'Возвращена',
  }))

  if (activeOnly.value) {
    result = result.filter(
      loan => loan.return_date === null
    )
  }

  return result
})

// выдача книги
async function issueBook() {
  error.value = ''
  success.value = ''

  const readerAvailable = availableReaders.value.some(
    reader => reader.id === selectedReader.value
  )

  const copyAvailable = availableCopies.value.some(
    copy => copy.id === selectedCopy.value
  )

  if (!ready.value || !readerAvailable || !copyAvailable) {
    error.value = 'Выберите доступного читателя и экземпляр'
    return
  }

  busy.value = true

  try {
    await api.post('api/loans/issue/', {
      reader: selectedReader.value,
      book_copy: selectedCopy.value,
    })

    success.value = 'Книга успешно выдана'

    selectedReader.value = null
    selectedCopy.value = null

    await loadData()
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    busy.value = false
  }
}

// возврат книги
async function returnBook(loanId) {
  if (!window.confirm('Подтвердить возврат книги?')) {
    return
  }

  busy.value = true
  error.value = ''
  success.value = ''

  try {
    await api.post(`api/loans/${loanId}/return/`)

    success.value = 'Книга успешно возвращена'

    await loadData()
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    busy.value = false
  }
}

onMounted(loadData)
</script>


<template>
  <v-container fluid>
    <h1 class="mb-4">Выдача и возврат книг</h1>

    <v-alert
      v-if="error"
      type="error"
      class="mb-4"
      style="white-space: pre-line"
    >
      {{ error }}
    </v-alert>

    <v-alert
      v-if="success"
      type="success"
      class="mb-4"
    >
      {{ success }}
    </v-alert>

    <!-- Краткая статистика -->
    <v-row class="mb-4">
      <v-col cols="12" sm="4">
        <v-card class="pa-4">
          <v-card-subtitle>Всего выдач</v-card-subtitle>
          <v-card-title class="text-h4">
            {{ loans.length }}
          </v-card-title>
        </v-card>
      </v-col>

      <v-col cols="12" sm="4">
        <v-card class="pa-4">
          <v-card-subtitle>Активных выдач</v-card-subtitle>
          <v-card-title class="text-h4">
            {{ activeCount }}
          </v-card-title>
        </v-card>
      </v-col>

      <v-col cols="12" sm="4">
        <v-card class="pa-4">
          <v-card-subtitle>Доступно экземпляров</v-card-subtitle>
          <v-card-title class="text-h4">
            {{ availableCopies.length }}
          </v-card-title>
        </v-card>
      </v-col>
    </v-row>

    <!-- Форма выдачи -->
    <v-card class="mb-6">
      <v-card-title>Выдать книгу</v-card-title>

      <v-card-text>
        <v-form @submit.prevent="issueBook">
          <v-row align="center">
            <v-col cols="12" md="5">
              <v-autocomplete
                v-model="selectedReader"
                :items="readerOptions"
                item-title="title"
                item-value="id"
                label="Читатель"
                variant="outlined"
                hide-details
                :disabled="busy || !ready"
              />
            </v-col>

            <v-col cols="12" md="5">
              <v-autocomplete
                v-model="selectedCopy"
                :items="copyOptions"
                item-title="title"
                item-value="id"
                label="Экземпляр книги"
                variant="outlined"
                hide-details
                :disabled="busy || !ready"
              />
            </v-col>

            <v-col cols="12" md="2">
              <v-btn
                type="submit"
                color="primary"
                :disabled="
                  busy ||
                  !ready ||
                  selectedReader === null ||
                  selectedCopy === null
                "
                block
              >
                Выдать
              </v-btn>
            </v-col>
          </v-row>
        </v-form>
      </v-card-text>
    </v-card>

    <!-- История выдач -->
    <v-card>
      <v-card-title>История выдач</v-card-title>

      <v-card-text>
        <div class="d-flex ga-3">
          <v-text-field
            v-model="search"
            label="Поиск"
            prepend-inner-icon="mdi-magnify"
            variant="outlined"
            density="compact"
            hide-details
            clearable
          />

          <v-btn
            icon="mdi-refresh"
            variant="text"
            :disabled="busy || loading"
            @click="loadData"
          />
        </div>

        <v-checkbox
          v-model="activeOnly"
          label="Только активные выдачи"
          hide-details
        />

        <v-data-table
          :headers="headers"
          :items="tableRows"
          :search="search"
          :loading="loading"
          :items-per-page="10"
          no-data-text="Нет выдач"
        >
          <template #item.return_date="{ item }">
            {{ item.return_date ?? '—' }}
          </template>

          <template #item.status="{ item }">
            <v-chip
              :color="item.return_date === null
                ? 'warning'
                : 'success'"
              size="small"
            >
              {{ item.status }}
            </v-chip>
          </template>

          <template #item.actions="{ item }">
            <v-btn
              v-if="item.return_date === null"
              color="primary"
              variant="text"
              :disabled="busy || !ready"
              @click="returnBook(item.id)"
            >
              Вернуть
            </v-btn>

            <span v-else>—</span>
          </template>
        </v-data-table>
      </v-card-text>
    </v-card>
  </v-container>
</template>
