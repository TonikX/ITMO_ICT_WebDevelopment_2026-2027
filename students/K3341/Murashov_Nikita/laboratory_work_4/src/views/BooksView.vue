<!--
  Экран каталога изданий (/books): поиск, фильтрация, сортировка и CRUD для библиотекаря.
  Эндпоинты: GET/POST /api/books/, PATCH/DELETE /api/books/{id}/.
-->
<template>
  <div>
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-5">
      <div>
        <h1 class="text-h5 font-weight-bold">Каталог изданий</h1>
        <p class="text-body-2 text-medium-emphasis mb-0">
          Поиск, фильтрация и учёт библиографических записей библиотечного фонда
        </p>
      </div>
      <v-btn
        v-if="auth.isLibrarian"
        color="primary"
        prepend-icon="mdi-book-plus"
        @click="openCreateDialog"
      >
        Добавить издание
      </v-btn>
    </div>

    <!-- Фильтры и поиск -->
    <v-card class="mb-5" variant="outlined">
      <v-card-text>
        <v-row dense align="center">
          <v-col cols="12" md="4">
            <v-text-field
              v-model="filters.search"
              label="Поиск по названию, автору, шифру, издательству"
              prepend-inner-icon="mdi-magnify"
              variant="outlined"
              density="compact"
              clearable
              hide-details
              @keyup.enter="fetchBooks"
            />
          </v-col>

          <v-col cols="12" sm="4" md="3">
            <v-combobox
              v-model="filters.section"
              :items="availableSections"
              label="Раздел"
              prepend-inner-icon="mdi-tag-outline"
              variant="outlined"
              density="compact"
              clearable
              hide-details
            />
          </v-col>

          <v-col cols="6" sm="4" md="2">
            <v-text-field
              v-model="filters.year"
              label="Год издания"
              type="number"
              prepend-inner-icon="mdi-calendar"
              variant="outlined"
              density="compact"
              clearable
              hide-details
              @keyup.enter="fetchBooks"
            />
          </v-col>

          <v-col cols="6" sm="4" md="3">
            <v-select
              v-model="filters.ordering"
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
        </v-row>

        <div class="d-flex justify-end ga-2 mt-3">
          <v-btn
            v-if="hasActiveFilters"
            variant="text"
            size="small"
            prepend-icon="mdi-filter-off"
            @click="resetFilters"
          >
            Сбросить фильтры
          </v-btn>
          <v-btn
            color="secondary"
            variant="tonal"
            size="small"
            prepend-icon="mdi-magnify"
            :loading="loading"
            @click="fetchBooks"
          >
            Найти
          </v-btn>
        </div>
      </v-card-text>
    </v-card>

    <!-- Таблица изданий -->
    <v-card variant="outlined">
      <v-data-table
        :headers="headers"
        :items="books"
        :loading="loading"
        item-value="id"
        hover
        no-data-text="Издания не найдены"
        loading-text="Загрузка каталога..."
        items-per-page-text="Записей на странице:"
      >
        <template #item.cipher="{ item }">
          <v-chip size="small" color="primary" variant="tonal" class="font-weight-medium">
            {{ item.cipher }}
          </v-chip>
        </template>

        <template #item.title="{ item }">
          <router-link
            :to="`/books/${item.id}`"
            class="text-primary font-weight-medium text-decoration-none book-link"
          >
            {{ item.title }}
          </router-link>
          <div class="text-caption text-medium-emphasis">
            {{ item.publisher }}
          </div>
        </template>

        <template #item.section="{ item }">
          <v-chip size="small" variant="outlined">
            {{ item.section }}
          </v-chip>
        </template>

        <template #item.total_active_copies="{ item }">
          <v-chip
            size="small"
            :color="copiesBadgeColor(item.total_active_copies)"
            variant="flat"
          >
            {{ item.total_active_copies }}
          </v-chip>
        </template>

        <template #item.actions="{ item }">
          <div class="d-flex align-center justify-end ga-1">
            <v-btn
              :to="`/books/${item.id}`"
              size="small"
              variant="tonal"
              color="primary"
              prepend-icon="mdi-eye-outline"
            >
              Открыть
            </v-btn>
            <template v-if="auth.isLibrarian">
              <v-btn
                icon="mdi-pencil-outline"
                size="small"
                variant="text"
                color="secondary"
                title="Редактировать"
                @click="openEditDialog(item)"
              />
              <v-btn
                icon="mdi-delete-outline"
                size="small"
                variant="text"
                color="error"
                title="Удалить"
                @click="openDeleteDialog(item)"
              />
            </template>
          </div>
        </template>
      </v-data-table>
    </v-card>

    <!-- Диалог создания / редактирования издания -->
    <v-dialog v-model="formDialog" max-width="620" persistent>
      <v-card>
        <v-card-title class="d-flex align-center justify-space-between">
          <span>{{ editingBook ? 'Редактирование издания' : 'Новое издание' }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" @click="closeFormDialog" />
        </v-card-title>
        <v-divider />

        <v-form ref="formRef" @submit.prevent="saveBook">
          <v-card-text class="pt-4">
            <v-row dense>
              <v-col cols="12">
                <v-text-field
                  v-model.trim="form.title"
                  label="Название *"
                  variant="outlined"
                  density="comfortable"
                  :rules="[rules.required, rules.max250]"
                />
              </v-col>

              <v-col cols="12">
                <v-text-field
                  v-model.trim="form.author"
                  label="Автор(ы) *"
                  variant="outlined"
                  density="comfortable"
                  :rules="[rules.required, rules.max250]"
                />
              </v-col>

              <v-col cols="12" sm="8">
                <v-text-field
                  v-model.trim="form.publisher"
                  label="Издательство *"
                  variant="outlined"
                  density="comfortable"
                  :rules="[rules.required, rules.max200]"
                />
              </v-col>

              <v-col cols="12" sm="4">
                <v-text-field
                  v-model.number="form.year"
                  label="Год издания *"
                  type="number"
                  variant="outlined"
                  density="comfortable"
                  :rules="[rules.required, rules.validYear]"
                />
              </v-col>

              <v-col cols="12" sm="6">
                <v-combobox
                  v-model="form.section"
                  :items="availableSections"
                  label="Раздел *"
                  variant="outlined"
                  density="comfortable"
                  :rules="[rules.required, rules.max150]"
                />
              </v-col>

              <v-col cols="12" sm="6">
                <v-text-field
                  v-model.trim="form.cipher"
                  label="Шифр книги *"
                  hint="Уникальный шифр издания (например, ББК-32.97-01)"
                  persistent-hint
                  variant="outlined"
                  density="comfortable"
                  :rules="[rules.required, rules.max64]"
                />
              </v-col>
            </v-row>
          </v-card-text>

          <v-divider />
          <v-card-actions class="pa-4">
            <v-spacer />
            <v-btn variant="text" :disabled="saving" @click="closeFormDialog">
              Отмена
            </v-btn>
            <v-btn color="primary" variant="flat" type="submit" :loading="saving">
              {{ editingBook ? 'Сохранить' : 'Добавить' }}
            </v-btn>
          </v-card-actions>
        </v-form>
      </v-card>
    </v-dialog>

    <!-- Диалог подтверждения удаления -->
    <v-dialog v-model="deleteDialog" max-width="460">
      <v-card>
        <v-card-title class="text-h6">Удалить издание?</v-card-title>
        <v-card-text>
          Вы действительно хотите удалить издание
          <strong>«{{ bookToDelete?.title }}»</strong>
          (шифр {{ bookToDelete?.cipher }})?
          <v-alert
            v-if="bookToDelete && bookToDelete.total_active_copies > 0"
            type="warning"
            variant="tonal"
            density="compact"
            class="mt-3"
          >
            У издания числятся активные экземпляры ({{ bookToDelete.total_active_copies }}).
            Удаление книги с привязанными экземплярами запрещено политикой учёта фонда.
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
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useNotifyStore } from '../stores/notify'
import { createBook, deleteBook, getBooks, updateBook } from '../api/library'

const auth = useAuthStore()
const notify = useNotifyStore()

const books = ref([])
const availableSections = ref([])
const loading = ref(false)
const saving = ref(false)
const deleting = ref(false)

const filters = reactive({
  search: '',
  section: null,
  year: '',
  ordering: 'title',
})

const orderingOptions = [
  { title: 'Название (А → Я)', value: 'title' },
  { title: 'Название (Я → А)', value: '-title' },
  { title: 'Год (сначала старые)', value: 'year' },
  { title: 'Год (сначала новые)', value: '-year' },
  { title: 'Шифр (по возрастанию)', value: 'cipher' },
]

const headers = [
  { title: 'Шифр', key: 'cipher', sortable: false },
  { title: 'Название', key: 'title', sortable: false },
  { title: 'Автор', key: 'author', sortable: false },
  { title: 'Раздел', key: 'section', sortable: false },
  { title: 'Год', key: 'year', align: 'center', sortable: false },
  { title: 'Активных экз.', key: 'total_active_copies', align: 'center', sortable: false },
  { title: 'Действия', key: 'actions', align: 'end', sortable: false },
]

const hasActiveFilters = computed(() =>
  Boolean(filters.search || filters.section || filters.year || filters.ordering !== 'title')
)

const formDialog = ref(false)
const formRef = ref(null)
const editingBook = ref(null)
const form = reactive({
  title: '',
  author: '',
  publisher: '',
  year: new Date().getFullYear(),
  section: '',
  cipher: '',
})

const deleteDialog = ref(false)
const bookToDelete = ref(null)

const rules = {
  required: (v) => (v !== null && v !== undefined && String(v).trim() !== '') || 'Обязательное поле',
  max64: (v) => !v || String(v).length <= 64 || 'Не более 64 символов',
  max150: (v) => !v || String(v).length <= 150 || 'Не более 150 символов',
  max200: (v) => !v || String(v).length <= 200 || 'Не более 200 символов',
  max250: (v) => !v || String(v).length <= 250 || 'Не более 250 символов',
  validYear: (v) => {
    const num = Number(v)
    return (Number.isInteger(num) && num >= 1400 && num <= 2100) || 'Укажите корректный год (1400–2100)'
  },
}

function copiesBadgeColor(count) {
  if (count <= 0) return 'grey'
  if (count <= 2) return 'warning'
  return 'success'
}

function normalizeList(data) {
  return Array.isArray(data) ? data : data?.results || []
}

// Загружает список изданий с учётом активных фильтров; на полном каталоге обновляет список разделов.
async function fetchBooks() {
  loading.value = true
  try {
    const params = {}
    if (filters.search && filters.search.trim()) params.search = filters.search.trim()
    if (filters.section && String(filters.section).trim()) params.section = String(filters.section).trim()
    if (filters.year !== '' && filters.year !== null) params.year = Number(filters.year)
    if (filters.ordering) params.ordering = filters.ordering

    const { data } = await getBooks(params)
    const list = normalizeList(data)
    books.value = list

    if (!params.search && !params.section && !params.year) {
      const uniqueSections = [...new Set(list.map((b) => b.section).filter(Boolean))].sort((a, b) =>
        a.localeCompare(b, 'ru')
      )
      availableSections.value = uniqueSections
    }
  } catch (err) {
    notify.error(err)
  } finally {
    loading.value = false
  }
}

// Debounce текстовых фильтров, чтобы не отправлять запрос на каждое нажатие клавиши.
let debounceTimer = null
let suppressWatch = false

function scheduleFetch() {
  if (suppressWatch) return
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    fetchBooks()
  }, 350)
}

watch(() => [filters.search, filters.year], scheduleFetch)
watch(
  () => [filters.section, filters.ordering],
  () => {
    if (!suppressWatch) fetchBooks()
  }
)

// Сброс всех фильтров без дублирующих вызовов API от вотчеров.
async function resetFilters() {
  suppressWatch = true
  clearTimeout(debounceTimer)
  filters.search = ''
  filters.section = null
  filters.year = ''
  filters.ordering = 'title'
  await nextTick()
  suppressWatch = false
  fetchBooks()
}

function openCreateDialog() {
  editingBook.value = null
  form.title = ''
  form.author = ''
  form.publisher = ''
  form.year = new Date().getFullYear()
  form.section = ''
  form.cipher = ''
  formDialog.value = true
}

function openEditDialog(book) {
  editingBook.value = book
  form.title = book.title
  form.author = book.author
  form.publisher = book.publisher
  form.year = book.year
  form.section = book.section
  form.cipher = book.cipher
  formDialog.value = true
}

function closeFormDialog() {
  formDialog.value = false
  editingBook.value = null
}

// Создание нового издания или обновление существующего через диалоговую форму.
async function saveBook() {
  const { valid } = await formRef.value.validate()
  if (!valid) return

  saving.value = true
  const payload = {
    title: form.title.trim(),
    author: form.author.trim(),
    publisher: form.publisher.trim(),
    year: Number(form.year),
    section: String(form.section).trim(),
    cipher: form.cipher.trim(),
  }

  try {
    if (editingBook.value) {
      await updateBook(editingBook.value.id, payload)
      notify.success('Издание обновлено')
    } else {
      await createBook(payload)
      notify.success('Издание добавлено в каталог')
    }
    closeFormDialog()
    await fetchBooks()
  } catch (err) {
    notify.error(err)
  } finally {
    saving.value = false
  }
}

function openDeleteDialog(book) {
  bookToDelete.value = book
  deleteDialog.value = true
}

// Удаление издания (сервер отклонит операцию, если к книге привязаны экземпляры).
async function confirmDelete() {
  if (!bookToDelete.value) return
  deleting.value = true
  try {
    await deleteBook(bookToDelete.value.id)
    notify.success(`Издание «${bookToDelete.value.title}» удалено`)
    deleteDialog.value = false
    bookToDelete.value = null
    await fetchBooks()
  } catch (err) {
    notify.error(err)
  } finally {
    deleting.value = false
  }
}

onMounted(fetchBooks)
onBeforeUnmount(() => clearTimeout(debounceTimer))
</script>

<style scoped>
.book-link:hover {
  text-decoration: underline !important;
}
</style>
