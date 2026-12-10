<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api'
import { getApiError } from '../utils/apiErrors'

// данные, получаемые из бэкенда
const readers = ref([])
const rooms = ref([])
const history = ref([])

// состония интерфейса
const search = ref('')
const loading = ref(false)
const busy = ref(false)
const error = ref('')
const success = ref('')
const ready = ref(false)

// выбранный читатель
const selectedId = ref(null)

// данные для перевода и перерегистрации
const targetRoom = ref(null)
const newCardNumber = ref('')

// состояние формы
const dialog = ref(false)
const editingId = ref(null)
const formError = ref('')

// уровни образования
const educationOptions = [
  { title: 'Начальное', value: 'primary' },
  { title: 'Среднее', value: 'secondary' },
  { title: 'Высшее', value: 'higher' },
]

// заголовки таблицы читателей
const headers = [
  { title: 'ФИО', key: 'name' },
  { title: 'Читательский билет', key: 'library_card_number' },
  { title: 'Текущий зал', key: 'roomName' },
  { title: 'Дата регистрации', key: 'last_registration_date' },
  { title: 'Статус', key: 'status' },
  { title: 'Действия', key: 'actions', sortable: false },
]

// создание пустой формы читателя
function emptyForm() {
  return {
    name: '',
    library_card_number: '',
    passport_series: '',
    passport_number: '',
    date_of_birth: '',
    address: '',
    phone_number: '',
    education: 'secondary',
    has_academic_degree: false,
    reader_room: null,
  }
}

const form = ref(emptyForm())

// загрузка данных
async function loadData() {
  loading.value = true
  ready.value = false
  error.value = ''

  try {
    const [readersResponse, roomsResponse, historyResponse] =
      await Promise.all([
        api.get('api/readers/'),
        api.get('api/rooms/'),
        api.get('api/reader-room-history/'),
      ])

    readers.value = readersResponse.data
    rooms.value = roomsResponse.data
    history.value = historyResponse.data

    ready.value = true
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    loading.value = false
  }
}

// поиск текущей (последней, актуальной) записи в истории читателя
function getActiveHistory(readerId) {
  return history.value.find(record =>
    record.reader === readerId &&
    record.end_date === null
  )
}

// получение названия зала по id
function getRoomName(roomId) {
  const room = rooms.value.find(item => item.id === roomId)

  return room?.name ?? 'Неизвестный зал'
}

// подготовка данных таблицы
const tableRows = computed(() => {
  return readers.value.map(reader => {
    const activeHistory = getActiveHistory(reader.id)

    return {
      ...reader,
      roomName: activeHistory
        ? getRoomName(activeHistory.reader_room)
        : '—',
      status: activeHistory
        ? 'Записан'
        : 'Выписан',
    }
  })
})

// получение выбранного читателя
const selectedReader = computed(() => {
  return readers.value.find(
    reader => reader.id === selectedId.value
  )
})

// текущий зал выбранного читателя (точнее его активная запись)
const selectedHistory = computed(() => {
  return getActiveHistory(selectedId.value)
})

// полная история выбранного читателя
const readerHistory = computed(() => {
  return history.value.filter(
    record => record.reader === selectedId.value
  )
})

// выбор читателя в таблице
function selectReader(id) {
  selectedId.value = id
  targetRoom.value = null
  newCardNumber.value = ''
  error.value = ''
  success.value = ''
}

// открытие формы записи
function openRegister() {
  editingId.value = null
  form.value = emptyForm()
  formError.value = ''
  dialog.value = true
}

// открытие формы редактирования
function openEdit() {
  const reader = selectedReader.value

  if (!reader) return

  editingId.value = reader.id

  form.value = {
    name: reader.name,
    library_card_number: reader.library_card_number,
    passport_series: reader.passport_series,
    passport_number: reader.passport_number,
    date_of_birth: reader.date_of_birth,
    address: reader.address,
    phone_number: reader.phone_number,
    education: reader.education,
    has_academic_degree: reader.has_academic_degree,
    reader_room: null,
  }

  formError.value = ''
  dialog.value = true
}

// сохранене формы (либо добавление либо изменение читателя)
async function saveReader() {
  formError.value = ''
  success.value = ''

  if (
    editingId.value === null &&
    form.value.reader_room === null
  ) {
    formError.value = 'Выберите читальный зал'
    return
  }

  busy.value = true

  try {
    if (editingId.value === null) {
      // запись нового читателя
      await api.post('api/readers/register/', form.value)

      success.value = 'Читатель успешно записан'
    } else {
      // изменяем только разрешённые поля
      const payload = {
        name: form.value.name,
        passport_series: form.value.passport_series,
        passport_number: form.value.passport_number,
        date_of_birth: form.value.date_of_birth,
        address: form.value.address,
        phone_number: form.value.phone_number,
        education: form.value.education,
        has_academic_degree: form.value.has_academic_degree,
      }

      await api.patch(
        `api/readers/${editingId.value}/`,
        payload
      )

      success.value = 'Данные читателя изменены'
    }

    dialog.value = false
    await loadData()
  } catch (e) {
    formError.value = getApiError(e)
  } finally {
    busy.value = false
  }
}

// выполнение специальной операции над читателем
// (для перевода, выписки или перерегистрации, нам только нужно передать соответствующие действию параметры)
async function runAction(action, payload, message) {
  if (!selectedReader.value) return

  busy.value = true
  error.value = ''
  success.value = ''

  try {
    await api.post(
      `api/readers/${selectedId.value}/${action}/`,
      payload
    )

    success.value = message
    targetRoom.value = null
    newCardNumber.value = ''

    await loadData()
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    busy.value = false
  }
}

// перевод или повторное зачисление
async function changeRoom() {
  if (targetRoom.value === null) {
    error.value = 'Выберите читальный зал'
    return
  }

  if (selectedHistory.value) {
    await runAction(
      'transfer',
      { reader_room: targetRoom.value },
      'Читатель переведён в другой зал'
    )
  } else {
    await runAction(
      'enroll',
      { reader_room: targetRoom.value },
      'Читатель повторно записан в библиотеку'
    )
  }
}

// перерегистрация
async function reregister() {
  const payload = {}

  if (newCardNumber.value.trim()) {
    payload.library_card_number =
      newCardNumber.value.trim()
  }

  await runAction(
    'reregister',
    payload,
    'Читатель успешно перерегистрирован'
  )
}

// выписка читателя
async function unregister() {
  if (!window.confirm('Выписать выбранного читателя?')) {
    return
  }

  await runAction(
    'unregister',
    {},
    'Читатель выписан из библиотеки'
  )
}

// исключение читателей с просроченной регистрацией
async function expelExpired() {
  if (!window.confirm('Исключить всех просроченных читателей?')) {
    return
  }

  busy.value = true
  error.value = ''
  success.value = ''

  try {
    const response = await api.post(
      'api/readers/expel-expired/'
    )

    success.value =
      `Исключено читателей: ${response.data.expelled_count}`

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
    <h1 class="mb-4">Читатели библиотеки</h1>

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

    <!-- Таблица читателей -->
    <v-card class="mb-6">
      <v-card-title>Список читателей</v-card-title>

      <v-card-text>
        <div class="d-flex flex-wrap ga-3 mb-4">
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
            color="primary"
            prepend-icon="mdi-account-plus"
            :disabled="busy || !ready"
            @click="openRegister"
          >
            Записать читателя
          </v-btn>

          <v-btn
            color="error"
            variant="outlined"
            :disabled="busy || !ready"
            @click="expelExpired"
          >
            Исключить просроченных
          </v-btn>

          <v-btn
            icon="mdi-refresh"
            variant="text"
            :disabled="loading || busy"
            @click="loadData"
          />
        </div>

        <v-data-table
          :headers="headers"
          :items="tableRows"
          :search="search"
          :loading="loading"
          :items-per-page="10"
          no-data-text="Нет читателей"
        >
          <template #item.status="{ item }">
            <v-chip
              :color="item.status === 'Записан'
                ? 'success'
                : 'grey'"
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
              @click="selectReader(item.id)"
            >
              Выбрать
            </v-btn>
          </template>
        </v-data-table>
      </v-card-text>
    </v-card>

    <!-- Управление выбранным читателем -->
    <v-card v-if="selectedReader" class="mb-6">
      <v-card-title>
        {{ selectedReader.name }}
      </v-card-title>

      <v-card-subtitle>
        Читательский билет:
        {{ selectedReader.library_card_number }}
      </v-card-subtitle>

      <v-card-text>
        <p class="mb-2">
          Статус:
          {{ selectedHistory ? 'Записан' : 'Выписан' }}
        </p>

        <p class="mb-4">
          Текущий зал:
          {{ selectedHistory
            ? getRoomName(selectedHistory.reader_room)
            : 'Не назначен' }}
        </p>

        <v-btn
          color="primary"
          prepend-icon="mdi-pencil"
          :disabled="busy || !ready"
          class="mb-4"
          @click="openEdit"
        >
          Изменить данные
        </v-btn>

        <v-divider class="mb-4" />

        <v-row>
          <!-- Перевод и повторное зачисление -->
          <v-col cols="12" md="6">
            <h3 class="mb-3">
              {{ selectedHistory
                ? 'Перевод в другой зал'
                : 'Повторное зачисление' }}
            </h3>

            <v-select
              v-model="targetRoom"
              :items="rooms"
              item-title="name"
              item-value="id"
              label="Читальный зал"
              variant="outlined"
              :disabled="busy || !ready"
            />

            <v-btn
              color="primary"
              :disabled="busy || !ready || targetRoom === null"
              @click="changeRoom"
            >
              {{ selectedHistory
                ? 'Перевести'
                : 'Зачислить' }}
            </v-btn>
          </v-col>

          <!-- Перерегистрация -->
          <v-col
            v-if="selectedHistory"
            cols="12"
            md="6"
          >
            <h3 class="mb-3">Перерегистрация</h3>

            <v-text-field
              v-model="newCardNumber"
              label="Новый номер билета (необязательно)"
              variant="outlined"
              :disabled="busy || !ready"
            />

            <v-btn
              color="primary"
              :disabled="busy || !ready"
              @click="reregister"
            >
              Перерегистрировать
            </v-btn>
          </v-col>
        </v-row>

        <v-divider class="my-4" />

        <v-btn
          v-if="selectedHistory"
          color="error"
          variant="outlined"
          :disabled="busy || !ready"
          @click="unregister"
        >
          Выписать читателя
        </v-btn>
      </v-card-text>
    </v-card>

    <!-- История читателя -->
    <v-card v-if="selectedReader">
      <v-card-title>
        История читальных залов
      </v-card-title>

      <v-card-text>
        <v-table>
          <thead>
            <tr>
              <th>Зал</th>
              <th>Начало</th>
              <th>Окончание</th>
              <th>Причина</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="record in readerHistory"
              :key="record.id"
            >
              <td>{{ getRoomName(record.reader_room) }}</td>

              <td>{{ record.start_date }}</td>

              <td>
                {{ record.end_date ?? 'По настоящее время' }}
              </td>

              <td>
                {{ record.reason === 'registration'
                  ? 'Запись в библиотеку'
                  : 'Перевод' }}
              </td>
            </tr>

            <tr v-if="readerHistory.length === 0">
              <td colspan="4">Нет записей</td>
            </tr>
          </tbody>
        </v-table>
      </v-card-text>
    </v-card>

    <!-- Форма создания и редактирования -->
    <v-dialog
      v-model="dialog"
      max-width="750"
      :persistent="busy"
    >
      <v-card class="pa-4">
        <v-card-title>
          {{ editingId === null
            ? 'Запись читателя'
            : 'Редактирование читателя' }}
        </v-card-title>

        <v-card-text>
          <v-alert
            v-if="formError"
            type="error"
            class="mb-4"
            style="white-space: pre-line"
          >
            {{ formError }}
          </v-alert>

          <v-form
            :disabled="busy"
            @submit.prevent="saveReader"
          >
            <v-text-field
              v-model="form.name"
              label="ФИО"
              variant="outlined"
              required
            />

            <v-text-field
              v-model="form.library_card_number"
              label="Номер читательского билета"
              variant="outlined"
              :readonly="editingId !== null"
              required
            />

            <v-row>
              <v-col cols="12" sm="6">
                <v-text-field
                  v-model="form.passport_series"
                  label="Серия паспорта"
                  maxlength="4"
                  inputmode="numeric"
                  variant="outlined"
                  required
                />
              </v-col>

              <v-col cols="12" sm="6">
                <v-text-field
                  v-model="form.passport_number"
                  label="Номер паспорта"
                  maxlength="6"
                  inputmode="numeric"
                  variant="outlined"
                  required
                />
              </v-col>
            </v-row>

            <v-text-field
              v-model="form.date_of_birth"
              label="Дата рождения"
              type="date"
              variant="outlined"
              required
            />

            <v-text-field
              v-model="form.address"
              label="Адрес"
              variant="outlined"
              required
            />

            <v-text-field
              v-model="form.phone_number"
              label="Номер телефона"
              maxlength="15"
              type="tel"
              variant="outlined"
              required
            />

            <v-select
              v-model="form.education"
              :items="educationOptions"
              label="Образование"
              variant="outlined"
            />

            <v-checkbox
              v-model="form.has_academic_degree"
              label="Имеется учёная степень"
            />

            <v-select
              v-if="editingId === null"
              v-model="form.reader_room"
              :items="rooms"
              item-title="name"
              item-value="id"
              label="Читальный зал"
              variant="outlined"
            />

            <div class="d-flex justify-end ga-2">
              <v-btn
                variant="text"
                :disabled="busy"
                @click="dialog = false"
              >
                Отмена
              </v-btn>

              <v-btn
                type="submit"
                color="primary"
                :loading="busy"
              >
                Сохранить
              </v-btn>
            </div>
          </v-form>
        </v-card-text>
      </v-card>
    </v-dialog>
  </v-container>
</template>
