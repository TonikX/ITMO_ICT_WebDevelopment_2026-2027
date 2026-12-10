<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api'
import { getApiError } from '../utils/apiErrors'

// данные с бэкенда
const copies = ref([])
const books = ref([])
const rooms = ref([])
const history = ref([])
const loans = ref([])

// состояния интерфейсв
const loading = ref(false)
const busy = ref(false)
const ready = ref(false)
const error = ref('')
const success = ref('')
const search = ref('')

// поля формы приёма экземпляра
const newBook = ref(null)
const newRoom = ref(null)

// управление выбранным экземпляром
const selectedId = ref(null)
const targetRoom = ref(null)

// заголовки таблицы bookCopy (экземпляров)
const headers = [
  { title: 'ID', key: 'id' },
  { title: 'Книга', key: 'bookName' },
  { title: 'Читальный зал', key: 'roomName' },
  { title: 'Статус', key: 'status' },
  { title: 'Дата списания', key: 'scrapped_at' },
  { title: 'Действия', key: 'actions', sortable: false },
]

async function loadData() {
  loading.value = true
  ready.value = false
  error.value = ''

  try {
    const [
      copiesResponse,
      booksResponse,
      roomsResponse,
      historyResponse,
      loansResponse,
    ] = await Promise.all([
      api.get('api/book-copies/'),
      api.get('api/books/'),
      api.get('api/rooms/'),
      api.get('api/book-copy-room-history/'),
      api.get('api/loans/'),
    ])

    copies.value = copiesResponse.data
    books.value = booksResponse.data
    rooms.value = roomsResponse.data
    history.value = historyResponse.data
    loans.value = loansResponse.data

    ready.value = true
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    loading.value = false
  }
}

// получение названия книги
function getBookName(bookId) {
  const book = books.value.find(
    item => item.id === bookId
  )

  return book?.name ?? `Книга #${bookId}`
}

// получение названия зала
function getRoomName(roomId) {
  const room = rooms.value.find(
    item => item.id === roomId
  )

  return room?.name ?? 'Неизвестный зал'
}

// поиск текущего зала экземпляра
function getActiveHistory(copyId) {
  return history.value.find(record =>
    record.book_copy === copyId &&
    record.end_date === null
  )
}

// проверка, выдан ли экземпляр
function isIssued(copyId) {
  return loans.value.some(loan =>
    loan.book_copy === copyId &&
    loan.return_date === null
  )
}

// определение статуса экземпляра
function getStatus(copy) {
  if (copy.scrapped_at !== null) {
    return 'Списан'
  }

  if (isIssued(copy.id)) {
    return 'Выдан'
  }

  if (!getActiveHistory(copy.id)) {
    return 'Не закреплён'
  }

  return 'Доступен'
}

// цвет статуса (для стилей)
function getStatusColor(status) {
  if (status === 'Доступен') return 'success'
  if (status === 'Выдан') return 'warning'

  return 'grey'
}

// подготовка данных таблицы
const tableRows = computed(() => {
  return copies.value.map(copy => {
    const activeHistory = getActiveHistory(copy.id)

    return {
      ...copy,
      bookName: getBookName(copy.book),
      roomName: activeHistory
        ? getRoomName(activeHistory.reader_room)
        : '—',
      status: getStatus(copy),
    }
  })
})

// выбранный экземпляр
const selectedCopy = computed(() => {
  return copies.value.find(
    copy => copy.id === selectedId.value
  )
})

// история выбранного экземпляра
const selectedHistory = computed(() => {
  return history.value.filter(
    record => record.book_copy === selectedId.value
  )
})

// можно ли перевести или списать экземпляр
const canManageCopy = computed(() => {
  return ready.value &&
    !!selectedCopy.value &&
    getStatus(selectedCopy.value) === 'Доступен'
})

// выбор экземпляра
function selectCopy(id) {
  selectedId.value = id
  targetRoom.value = null
  error.value = ''
  success.value = ''
}

// приём нового экземпляра
async function acceptCopy() {
  if (newBook.value === null || newRoom.value === null) {
    error.value = 'Выберите книгу и читальный зал'
    return
  }

  busy.value = true
  error.value = ''
  success.value = ''

  try {
    await api.post('api/book-copies/accept/', {
      book: newBook.value,
      reader_room: newRoom.value,
    })

    success.value = 'Экземпляр успешно принят'
    newBook.value = null
    newRoom.value = null

    await loadData()
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    busy.value = false
  }
}

// перевод экземпляра в другой зал
async function transferCopy() {
  if (!canManageCopy.value) return

  if (targetRoom.value === null) {
    error.value = 'Выберите читальный зал'
    return
  }

  busy.value = true
  error.value = ''
  success.value = ''

  try {
    await api.post(
      `api/book-copies/${selectedId.value}/transfer/`,
      { reader_room: targetRoom.value }
    )

    success.value = 'Экземпляр переведён в другой зал'
    targetRoom.value = null

    await loadData()
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    busy.value = false
  }
}

// списание экземпляра
async function scrapCopy() {
  if (!canManageCopy.value) return

  if (!window.confirm('Списать выбранный экземпляр?')) {
    return
  }

  busy.value = true
  error.value = ''
  success.value = ''

  try {
    await api.post(
      `api/book-copies/${selectedId.value}/scrap/`
    )

    success.value = 'Экземпляр успешно списан'
    targetRoom.value = null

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
    <h1 class="mb-4">Экземпляры книг</h1>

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

    <v-card class="mb-6">
      <v-card-title>Приём нового экземпляра</v-card-title>

      <v-card-text>
        <v-form @submit.prevent="acceptCopy">
          <v-row align="center">
            <v-col cols="12" md="5">
              <v-autocomplete
                v-model="newBook"
                :items="books"
                item-title="name"
                item-value="id"
                label="Книга"
                variant="outlined"
                hide-details
                :disabled="busy || !ready"
              />
            </v-col>

            <v-col cols="12" md="4">
              <v-select
                v-model="newRoom"
                :items="rooms"
                item-title="name"
                item-value="id"
                label="Читальный зал"
                variant="outlined"
                hide-details
                :disabled="busy || !ready"
              />
            </v-col>

            <v-col cols="12" md="3">
              <v-btn
                type="submit"
                color="primary"
                prepend-icon="mdi-plus"
                :disabled="!ready || busy"
                block
              >
                Принять экземпляр
              </v-btn>
            </v-col>
          </v-row>
        </v-form>
      </v-card-text>
    </v-card>

    <v-card class="mb-6">
      <v-card-title>Список экземпляров</v-card-title>

      <v-card-text>
        <div class="d-flex ga-3 mb-4">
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

        <v-data-table
          :headers="headers"
          :items="tableRows"
          :search="search"
          :loading="loading"
          :items-per-page="10"
          no-data-text="Нет экземпляров"
        >
          <template #item.status="{ item }">
            <v-chip
              :color="getStatusColor(item.status)"
              size="small"
            >
              {{ item.status }}
            </v-chip>
          </template>

          <template #item.actions="{ item }">
            <v-btn
              color="primary"
              variant="text"
              :disabled="busy || !ready"
              @click="selectCopy(item.id)"
            >
              Выбрать
            </v-btn>
          </template>
        </v-data-table>
      </v-card-text>
    </v-card>

    <!-- управление вбранным экземпляром -->
    <v-card v-if="selectedCopy" class="mb-6">
      <v-card-title>
        Экземпляр №{{ selectedCopy.id }}
      </v-card-title>

      <v-card-subtitle>
        {{ getBookName(selectedCopy.book) }}
      </v-card-subtitle>

      <v-card-text>
        <p class="mb-4">
          Статус: {{ getStatus(selectedCopy) }}
        </p>

        <template v-if="canManageCopy">
          <v-select
            v-model="targetRoom"
            :items="rooms"
            item-title="name"
            item-value="id"
            label="Новый читальный зал"
            variant="outlined"
            :disabled="busy"
          />

          <div class="d-flex flex-wrap ga-3">
            <v-btn
              color="primary"
              :disabled="busy || targetRoom === null"
              @click="transferCopy"
            >
              Перевести
            </v-btn>

            <v-btn
              color="error"
              variant="outlined"
              :disabled="busy"
              @click="scrapCopy"
            >
              Списать экземпляр
            </v-btn>
          </div>
        </template>

        <v-alert
          v-else-if="ready"
          type="info"
          variant="tonal"
        >
          Перевод и списание сейчас недоступны.
        </v-alert>
      </v-card-text>
    </v-card>

    <v-card v-if="selectedCopy">
      <v-card-title>История перемещений</v-card-title>

      <v-card-text>
        <v-table>
          <thead>
            <tr>
              <th>Читальный зал</th>
              <th>Дата начала</th>
              <th>Дата окончания</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="record in selectedHistory"
              :key="record.id"
            >
              <td>{{ getRoomName(record.reader_room) }}</td>
              <td>{{ record.start_date }}</td>
              <td>
                {{ record.end_date ?? 'По настоящее время' }}
              </td>
            </tr>

            <tr v-if="selectedHistory.length === 0">
              <td colspan="3">Нет записей</td>
            </tr>
          </tbody>
        </v-table>
      </v-card-text>
    </v-card>
  </v-container>
</template>
