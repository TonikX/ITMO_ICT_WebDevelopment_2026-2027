<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api'
import { getApiError } from '../utils/apiErrors'

// результаты аналитических запросов
const overdueReaders = ref([])
const rareBookReaders = ref([])
const youngCount = ref(0)
const education = ref(null)

// данные для поиска книг читателя
const readers = ref([])
const selectedReader = ref(null)
const readerBooks = ref([])
const booksLoaded = ref(false)

// состояния интерфейса
const loading = ref(false)
const booksLoading = ref(false)
const ready = ref(false)
const error = ref('')
const booksError = ref('')

// заголовки таблиц
const readerHeaders = [
  { title: 'ФИО', key: 'name' },
  { title: 'Читательский билет', key: 'library_card_number' },
]

const bookHeaders = [
  { title: 'Название', key: 'name' },
  { title: 'Код книги', key: 'code' },
  { title: 'Год издания', key: 'year_of_publication' },
]

// варианты выбора читателя
const readerOptions = computed(() => {
  return readers.value.map(reader => ({
    id: reader.id,
    title: `${reader.name} (${reader.library_card_number})`,
  }))
})

// названия степеней? образования
const educationFields = [
  { key: 'primary', label: 'Начальное образование' },
  { key: 'secondary', label: 'Среднее образование' },
  { key: 'higher', label: 'Высшее образование' },
  { key: 'academic_degree', label: 'Имеют учёную степень' },
]

// загрузка общей аналитики
async function loadAnalytics() {
  loading.value = true
  ready.value = false
  error.value = ''

  try {
    const [
      overdueResponse,
      rareResponse,
      youngResponse,
      educationResponse,
      readersResponse,
    ] = await Promise.all([
      api.get('api/analytics/overdue-readers/'),
      api.get('api/analytics/rare-book-readers/'),
      api.get('api/analytics/young-readers/'),
      api.get('api/analytics/education/'),
      api.get('api/readers/'),
    ])

    overdueReaders.value = overdueResponse.data
    rareBookReaders.value = rareResponse.data
    youngCount.value = youngResponse.data.count
    education.value = educationResponse.data
    readers.value = readersResponse.data

    ready.value = true
  } catch (e) {
    error.value = getApiError(e)
  } finally {
    loading.value = false
  }
}

// очистка предыдущего результата поиска
function clearReaderBooks() {
  readerBooks.value = []
  booksLoaded.value = false
  booksError.value = ''
}

// получение книг выбранного читателя
async function loadReaderBooks() {
  clearReaderBooks()

  if (selectedReader.value === null) {
    booksError.value = 'Выберите читателя'
    return
  }

  booksLoading.value = true

  try {
    const response = await api.get(
      `api/readers/${selectedReader.value}/books/`
    )

    readerBooks.value = response.data
    booksLoaded.value = true
  } catch (e) {
    booksError.value = getApiError(e)
  } finally {
    booksLoading.value = false
  }
}

onMounted(loadAnalytics)
</script>


<template>
  <v-container fluid>
    <div class="d-flex align-center justify-space-between mb-4">
      <h1>Аналитика библиотеки</h1>

      <v-btn
        prepend-icon="mdi-refresh"
        variant="outlined"
        :loading="loading"
        :disabled="booksLoading"
        @click="loadAnalytics"
      >
        Обновить
      </v-btn>
    </div>

    <v-alert
      v-if="error"
      type="error"
      class="mb-4"
      style="white-space: pre-line"
    >
      {{ error }}
    </v-alert>

    <v-progress-linear
      v-if="loading"
      indeterminate
      color="primary"
      class="mb-4"
    />

    <template v-if="ready">
      <!-- основные показатели -->
      <v-row class="mb-4">
        <v-col cols="12" sm="4">
          <v-card class="pa-4">
            <v-icon
              icon="mdi-account-group"
              color="primary"
              size="32"
            />

            <v-card-subtitle>
              Читателей младше 20 лет
            </v-card-subtitle>

            <v-card-title class="text-h4">
              {{ youngCount }}
            </v-card-title>
          </v-card>
        </v-col>

        <v-col cols="12" sm="4">
          <v-card class="pa-4">
            <v-icon
              icon="mdi-clock-alert"
              color="warning"
              size="32"
            />

            <v-card-subtitle>
              Читателей с просрочкой
            </v-card-subtitle>

            <v-card-title class="text-h4">
              {{ overdueReaders.length }}
            </v-card-title>
          </v-card>
        </v-col>

        <v-col cols="12" sm="4">
          <v-card class="pa-4">
            <v-icon
              icon="mdi-book-star"
              color="primary"
              size="32"
            />

            <v-card-subtitle>
              Читателей с редкими книгами
            </v-card-subtitle>

            <v-card-title class="text-h4">
              {{ rareBookReaders.length }}
            </v-card-title>
          </v-card>
        </v-col>
      </v-row>

      <v-card v-if="education" class="mb-6">
        <v-card-title>
          Статистика образования
        </v-card-title>

        <v-card-text>
          <p class="mb-4">
            Всего активных читателей:
            {{ education.total_readers }}
          </p>

          <div
            v-for="field in educationFields"
            :key="field.key"
            class="mb-4"
          >
            <div class="d-flex justify-space-between mb-2">
              <span>{{ field.label }}</span>
              <span>{{ education[field.key] }}%</span>
            </div>

            <v-progress-linear
              :model-value="education[field.key]"
              color="primary"
              height="10"
              rounded
            />
          </div>
        </v-card-text>
      </v-card>

      <v-card class="mb-6">
        <v-card-title>
          Читатели с просроченными выдачами
        </v-card-title>

        <v-card-subtitle>
          Не вернули книгу, выданную более месяца назад
        </v-card-subtitle>

        <v-data-table
          :headers="readerHeaders"
          :items="overdueReaders"
          :items-per-page="5"
          no-data-text="Просроченных выдач нет"
        />
      </v-card>

      <v-card class="mb-6">
        <v-card-title>
          Читатели с редкими книгами
        </v-card-title>

        <v-card-subtitle>
          Книги с количеством экземпляров не более двух
        </v-card-subtitle>

        <v-data-table
          :headers="readerHeaders"
          :items="rareBookReaders"
          :items-per-page="5"
          no-data-text="Нет таких читателей"
        />
      </v-card>

      <v-card>
        <v-card-title>
          Книги конкретного читателя
        </v-card-title>

        <v-card-text>
          <v-alert
            v-if="booksError"
            type="error"
            class="mb-4"
          >
            {{ booksError }}
          </v-alert>

          <v-form @submit.prevent="loadReaderBooks">
            <v-row align="center">
              <v-col cols="12" md="9">
                <v-autocomplete
                  v-model="selectedReader"
                  :items="readerOptions"
                  item-title="title"
                  item-value="id"
                  label="Читатель"
                  variant="outlined"
                  hide-details
                  :disabled="booksLoading"
                  @update:model-value="clearReaderBooks"
                />
              </v-col>

              <v-col cols="12" md="3">
                <v-btn
                  type="submit"
                  color="primary"
                  :loading="booksLoading"
                  :disabled="selectedReader === null"
                  block
                >
                  Показать книги
                </v-btn>
              </v-col>
            </v-row>
          </v-form>

          <v-data-table
            v-if="booksLoaded"
            :headers="bookHeaders"
            :items="readerBooks"
            class="mt-4"
            no-data-text="За читателем нет закреплённых книг"
          />
        </v-card-text>
      </v-card>
    </template>
  </v-container>
</template>
