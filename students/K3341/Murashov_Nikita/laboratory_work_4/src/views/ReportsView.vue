<!-- Экран аналитических отчётов и выборок (доступен только библиотекарю):
     объединяет 5 регламентных выборок и месячный отчёт (/api/reports/*, /api/readers/). -->
<template>
  <div>
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-4">
      <div>
        <h1 class="text-h5 font-weight-bold">Аналитические отчёты и выборки</h1>
        <div class="text-body-2 text-medium-emphasis">
          Оперативные запросы по фонду, читателям и ежемесячная сводка библиотеки
        </div>
      </div>
    </div>

    <v-card variant="outlined">
      <v-tabs
        v-model="activeTab"
        color="primary"
        bg-color="surface"
        show-arrows
      >
        <v-tab value="reader-books" prepend-icon="mdi-book-account-outline">
          Книги у читателя
        </v-tab>
        <v-tab value="overdue" prepend-icon="mdi-clock-alert-outline">
          Должники (&gt; 1 мес.)
        </v-tab>
        <v-tab value="rare" prepend-icon="mdi-diamond-stone">
          Редкие книги (≤ 2 экз.)
        </v-tab>
        <v-tab value="under-20" prepend-icon="mdi-account-school-outline">
          Младше 20 лет
        </v-tab>
        <v-tab value="education" prepend-icon="mdi-chart-bar">
          Образование и степень
        </v-tab>
        <v-tab value="monthly" prepend-icon="mdi-calendar-month-outline">
          Месячный отчёт
        </v-tab>
      </v-tabs>
      <v-divider />

      <v-window v-model="activeTab">
        <!-- Вкладка 1: Книги у читателя -->
        <v-window-item value="reader-books">
          <v-card-text>
            <v-row dense align="center" class="mb-4">
              <v-col cols="12" md="7">
                <v-autocomplete
                  v-model="selectedReaderId"
                  :items="readerSelectItems"
                  item-title="title"
                  item-value="value"
                  label="Выберите читателя"
                  placeholder="Начните вводить ФИО или номер билета"
                  variant="outlined"
                  density="compact"
                  hide-details
                  :loading="loadingReaders"
                  @update:model-value="loadReaderBooks"
                >
                  <template #item="{ props, item }">
                    <v-list-item v-bind="props" :title="item.raw.title" :subtitle="item.raw.subtitle">
                      <template #append>
                        <v-chip
                          size="x-small"
                          :color="item.raw.isActive ? 'success' : 'grey'"
                          variant="tonal"
                        >
                          {{ item.raw.isActive ? 'Активен' : 'Исключён' }}
                        </v-chip>
                      </template>
                    </v-list-item>
                  </template>
                </v-autocomplete>
              </v-col>
              <v-col cols="12" md="3">
                <v-btn
                  color="primary"
                  prepend-icon="mdi-file-search-outline"
                  :disabled="!selectedReaderId"
                  :loading="loading.readerBooks"
                  @click="loadReaderBooks"
                >
                  Сформировать
                </v-btn>
              </v-col>
            </v-row>

            <v-alert
              v-if="!selectedReaderId"
              type="info"
              variant="tonal"
              density="compact"
            >
              Выберите читателя из списка, чтобы увидеть закреплённые за ним книги.
            </v-alert>

            <template v-else-if="readerBooksReport">
              <v-card variant="tonal" color="primary" class="mb-4">
                <v-card-text class="d-flex flex-wrap align-center justify-space-between ga-3">
                  <div>
                    <div class="text-subtitle-1 font-weight-bold">
                      {{ readerBooksReport.reader_name }}
                    </div>
                    <div class="text-body-2">
                      Читательский билет: <strong>{{ readerBooksReport.ticket_number }}</strong>
                    </div>
                  </div>
                  <v-chip color="primary" variant="flat" size="large">
                    Книг на руках: {{ readerBooksReport.count }}
                  </v-chip>
                </v-card-text>
              </v-card>

              <v-data-table
                :headers="readerBooksHeaders"
                :items="readerBooksReport.loans || []"
                :loading="loading.readerBooks"
                no-data-text="У выбранного читателя нет книг на руках"
                density="comfortable"
              >
                <template #item.book_title="{ item }">
                  <router-link
                    :to="`/books/${item.book_id}`"
                    class="text-decoration-none font-weight-medium text-primary"
                  >
                    {{ item.book_title }}
                  </router-link>
                </template>
                <template #item.hall_number="{ item }">
                  Зал №{{ item.hall_number }}
                </template>
                <template #item.issued_at="{ item }">
                  {{ formatDateTime(item.issued_at) }}
                </template>
              </v-data-table>
            </template>
          </v-card-text>
        </v-window-item>

        <!-- Вкладка 2: Должники (> 1 мес.) -->
        <v-window-item value="overdue">
          <v-card-text>
            <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-4">
              <div class="d-flex align-center ga-3">
                <v-chip
                  :color="(overdueReport?.count || 0) > 0 ? 'error' : 'success'"
                  variant="flat"
                  size="large"
                  prepend-icon="mdi-clock-alert-outline"
                >
                  Просроченных выдач: {{ overdueReport?.count ?? 0 }}
                </v-chip>
                <span class="text-body-2 text-medium-emphasis">
                  Читатели, взявшие книгу более календарного месяца назад
                </span>
              </div>
              <v-btn
                variant="tonal"
                prepend-icon="mdi-refresh"
                :loading="loading.overdue"
                @click="loadOverdue"
              >
                Обновить
              </v-btn>
            </div>

            <v-data-table
              :headers="overdueHeaders"
              :items="overdueReport?.loans || []"
              :loading="loading.overdue"
              no-data-text="Читателей с просроченными выдачами нет"
              density="comfortable"
            >
              <template #item.ticket_number="{ item }">
                <span class="font-weight-medium">{{ item.ticket_number }}</span>
              </template>
              <template #item.book_title="{ item }">
                <router-link
                  :to="`/books/${item.book_id}`"
                  class="text-decoration-none font-weight-medium text-primary"
                >
                  {{ item.book_title }}
                </router-link>
                <div class="text-caption text-medium-emphasis">Шифр: {{ item.book_cipher }}</div>
              </template>
              <template #item.hall_number="{ item }">
                Зал №{{ item.hall_number }}
              </template>
              <template #item.issued_at="{ item }">
                <div>{{ formatDateTime(item.issued_at) }}</div>
                <v-chip size="x-small" color="error" variant="tonal" class="mt-1">
                  {{ daysSince(item.issued_at) }} дн. на руках
                </v-chip>
              </template>
            </v-data-table>
          </v-card-text>
        </v-window-item>

        <!-- Вкладка 3: Редкие книги (≤ 2 экз.) -->
        <v-window-item value="rare">
          <v-card-text>
            <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-4">
              <div class="d-flex align-center ga-3">
                <v-chip
                  color="warning"
                  variant="flat"
                  size="large"
                  prepend-icon="mdi-diamond-stone"
                >
                  На руках редких экземпляров: {{ rareReport?.count ?? 0 }}
                </v-chip>
                <span class="text-body-2 text-medium-emphasis">
                  Книги, число активных экземпляров которых в библиотеке ≤ 2
                </span>
              </div>
              <v-btn
                variant="tonal"
                prepend-icon="mdi-refresh"
                :loading="loading.rare"
                @click="loadRare"
              >
                Обновить
              </v-btn>
            </div>

            <v-data-table
              :headers="rareHeaders"
              :items="rareReport?.items || []"
              :loading="loading.rare"
              no-data-text="Редких книг на руках у читателей нет"
              density="comfortable"
            >
              <template #item.book_title="{ item }">
                <router-link
                  :to="`/books/${item.book_id}`"
                  class="text-decoration-none font-weight-medium text-primary"
                >
                  {{ item.book_title }}
                </router-link>
              </template>
              <template #item.total_copies_in_library="{ item }">
                <v-chip
                  size="small"
                  :color="item.total_copies_in_library <= 1 ? 'error' : 'warning'"
                  variant="flat"
                >
                  {{ item.total_copies_in_library }} экз.
                </v-chip>
              </template>
              <template #item.reader_name="{ item }">
                <div class="font-weight-medium">{{ item.reader_name }}</div>
                <div class="text-caption text-medium-emphasis">Билет: {{ item.ticket_number }}</div>
              </template>
              <template #item.issued_at="{ item }">
                {{ formatDateTime(item.issued_at) }}
              </template>
            </v-data-table>
          </v-card-text>
        </v-window-item>

        <!-- Вкладка 4: Читатели младше 20 лет -->
        <v-window-item value="under-20">
          <v-card-text>
            <v-row dense class="mb-4" align="stretch">
              <v-col cols="12" sm="6" md="4">
                <v-card color="primary" variant="tonal" height="100%">
                  <v-card-text class="d-flex align-center justify-space-between">
                    <div>
                      <div class="text-overline">Читателей младше 20 лет</div>
                      <div class="text-h3 font-weight-bold">{{ under20Report?.count ?? 0 }}</div>
                      <div v-if="under20Report?.as_of" class="text-caption mt-1">
                        По состоянию на {{ formatDate(under20Report.as_of) }}
                      </div>
                    </div>
                    <v-icon size="48" color="primary">mdi-account-school-outline</v-icon>
                  </v-card-text>
                </v-card>
              </v-col>
              <v-col cols="12" sm="6" md="8" class="d-flex align-start justify-end">
                <v-btn
                  variant="tonal"
                  prepend-icon="mdi-refresh"
                  :loading="loading.under20"
                  @click="loadUnder20"
                >
                  Обновить
                </v-btn>
              </v-col>
            </v-row>

            <v-data-table
              :headers="under20Headers"
              :items="under20Report?.readers || []"
              :loading="loading.under20"
              no-data-text="Активных читателей младше 20 лет нет"
              density="comfortable"
            >
              <template #item.ticket_number="{ item }">
                <span class="font-weight-medium text-primary">{{ item.ticket_number }}</span>
              </template>
              <template #item.birth_date="{ item }">
                {{ formatDate(item.birth_date) }}
              </template>
              <template #item.age="{ item }">
                {{ computeAge(item.birth_date, under20Report?.as_of) }} лет
              </template>
            </v-data-table>
          </v-card-text>
        </v-window-item>

        <!-- Вкладка 5: Образование и учёная степень -->
        <v-window-item value="education">
          <v-card-text>
            <div class="d-flex justify-end mb-3">
              <v-btn
                variant="tonal"
                prepend-icon="mdi-refresh"
                :loading="loading.education"
                @click="loadEducation"
              >
                Обновить
              </v-btn>
            </div>

            <v-progress-linear v-if="loading.education" indeterminate color="primary" class="mb-4" />

            <template v-if="educationReport">
              <v-row dense class="mb-4">
                <v-col cols="12" sm="6">
                  <v-card variant="tonal" color="primary">
                    <v-card-text class="d-flex align-center justify-space-between">
                      <div>
                        <div class="text-overline">Всего активных читателей</div>
                        <div class="text-h3 font-weight-bold">
                          {{ educationReport.total_active_readers }}
                        </div>
                      </div>
                      <v-icon size="44" color="primary">mdi-account-group-outline</v-icon>
                    </v-card-text>
                  </v-card>
                </v-col>
                <v-col cols="12" sm="6">
                  <v-card variant="tonal" color="indigo">
                    <v-card-text class="d-flex align-center justify-space-between">
                      <div>
                        <div class="text-overline">С учёной степенью</div>
                        <div class="text-h3 font-weight-bold">
                          {{ educationReport.academic_degree?.percent ?? 0 }}%
                        </div>
                        <div class="text-caption">
                          {{ educationReport.academic_degree?.count ?? 0 }} из
                          {{ educationReport.total_active_readers }} читателей
                        </div>
                      </div>
                      <v-icon size="44" color="indigo">mdi-school-outline</v-icon>
                    </v-card-text>
                  </v-card>
                </v-col>
              </v-row>

              <v-card variant="outlined">
                <v-card-title class="text-subtitle-1 font-weight-bold">
                  Распределение по уровню образования
                </v-card-title>
                <v-card-text>
                  <div
                    v-for="row in educationBreakdownRows"
                    :key="row.key"
                    class="mb-4"
                  >
                    <div class="d-flex justify-space-between text-body-2 mb-1">
                      <span class="font-weight-medium">{{ row.label }}</span>
                      <span>
                        <strong>{{ row.count }}</strong> чел. ({{ row.percent }}%)
                      </span>
                    </div>
                    <v-progress-linear
                      :model-value="row.percent"
                      :color="row.color"
                      height="22"
                      rounded
                    >
                      <template #default="{ value }">
                        <strong class="text-caption">{{ Number(value).toFixed(1) }}%</strong>
                      </template>
                    </v-progress-linear>
                  </div>

                  <v-divider class="my-4" />

                  <div>
                    <div class="d-flex justify-space-between text-body-2 mb-1">
                      <span class="font-weight-medium">Доля читателей с учёной степенью (отдельно)</span>
                      <span>
                        <strong>{{ educationReport.academic_degree?.count ?? 0 }}</strong> чел.
                        ({{ educationReport.academic_degree?.percent ?? 0 }}%)
                      </span>
                    </div>
                    <v-progress-linear
                      :model-value="educationReport.academic_degree?.percent ?? 0"
                      color="indigo"
                      height="22"
                      rounded
                    >
                      <template #default="{ value }">
                        <strong class="text-caption">{{ Number(value).toFixed(1) }}%</strong>
                      </template>
                    </v-progress-linear>
                  </div>
                </v-card-text>
              </v-card>
            </template>
          </v-card-text>
        </v-window-item>

        <!-- Вкладка 6: Месячный отчёт -->
        <v-window-item value="monthly">
          <v-card-text>
            <v-row dense align="center" class="mb-4">
              <v-col cols="12" sm="4" md="3">
                <v-select
                  v-model="monthlyParams.year"
                  :items="yearOptions"
                  label="Год"
                  variant="outlined"
                  density="compact"
                  hide-details
                />
              </v-col>
              <v-col cols="12" sm="4" md="3">
                <v-select
                  v-model="monthlyParams.month"
                  :items="monthOptions"
                  item-title="title"
                  item-value="value"
                  label="Месяц"
                  variant="outlined"
                  density="compact"
                  hide-details
                />
              </v-col>
              <v-col cols="12" sm="4" md="3">
                <v-btn
                  color="primary"
                  prepend-icon="mdi-file-chart-outline"
                  :loading="loading.monthly"
                  @click="loadMonthly"
                >
                  Сформировать
                </v-btn>
              </v-col>
            </v-row>

            <v-progress-linear v-if="loading.monthly" indeterminate color="primary" class="mb-4" />

            <template v-if="monthlyReport">
              <!-- Сводка по новым записям за месяц -->
              <v-row dense class="mb-4">
                <v-col cols="12" md="4">
                  <v-card color="primary" variant="tonal" height="100%">
                    <v-card-text>
                      <div class="text-overline">Новых читателей за период</div>
                      <div class="text-h3 font-weight-bold">
                        {{ monthlyReport.new_registrations_total }}
                      </div>
                      <div class="text-caption mt-1">
                        {{ monthName(monthlyReport.month) }} {{ monthlyReport.year }} г.
                      </div>
                    </v-card-text>
                  </v-card>
                </v-col>

                <v-col cols="12" md="8">
                  <v-card variant="outlined" height="100%">
                    <v-card-title class="text-subtitle-2 text-medium-emphasis pb-1">
                      Новые записи в разрезе читальных залов
                    </v-card-title>
                    <v-card-text>
                      <div
                        v-if="monthlyReport.new_registrations_by_hall?.length"
                        class="d-flex flex-wrap ga-2"
                      >
                        <v-chip
                          v-for="h in monthlyReport.new_registrations_by_hall"
                          :key="h.hall_id"
                          :color="h.new_readers > 0 ? 'primary' : 'default'"
                          variant="tonal"
                          size="default"
                        >
                          Зал №{{ h.hall_number }} ({{ h.hall_name }}):
                          <strong class="ml-1">+{{ h.new_readers }}</strong>
                        </v-chip>
                      </div>
                      <div v-else class="text-body-2 text-medium-emphasis">
                        Данные по залам отсутствуют.
                      </div>
                    </v-card-text>
                  </v-card>
                </v-col>
              </v-row>

              <!-- Ежедневная таблица -->
              <v-card variant="outlined">
                <v-card-title class="text-subtitle-1 font-weight-bold">
                  Ежедневная сводка по фонду и читателям
                </v-card-title>
                <v-data-table
                  :headers="monthlyHeaders"
                  :items="monthlyDailyRows"
                  :loading="loading.monthly"
                  :items-per-page="31"
                  density="compact"
                  no-data-text="Нет ежедневных данных за выбранный месяц"
                  hover
                >
                  <template #item.date="{ item }">
                    <span class="font-weight-medium">{{ formatDate(item.date) }}</span>
                  </template>
                  <template #item.total_books="{ item }">
                    <v-chip size="x-small" color="primary" variant="tonal">
                      {{ item.total_books }}
                    </v-chip>
                  </template>
                  <template #item.total_readers="{ item }">
                    <v-chip size="x-small" color="teal" variant="tonal">
                      {{ item.total_readers }}
                    </v-chip>
                  </template>
                  <template
                    v-for="hall in monthlyHallsList"
                    :key="hall.hall_id"
                    #[`item.hall_${hall.hall_id}`]="{ item }"
                  >
                    <span class="text-body-2">
                      {{ item[`hall_${hall.hall_id}_books`] }} кн. /
                      {{ item[`hall_${hall.hall_id}_readers`] }} чит.
                    </span>
                  </template>
                </v-data-table>
              </v-card>
            </template>
          </v-card-text>
        </v-window-item>
      </v-window>
    </v-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { useNotifyStore } from '../stores/notify'
import {
  getReaders,
  getReaderBooksReport,
  getOverdueReadersReport,
  getRareBookHoldersReport,
  getReadersUnder20Report,
  getEducationStatsReport,
  getMonthlyReport,
} from '../api/library'

const notify = useNotifyStore()

const activeTab = ref('reader-books')

const loadingReaders = ref(false)
const loading = reactive({
  readerBooks: false,
  overdue: false,
  rare: false,
  under20: false,
  education: false,
  monthly: false,
})

const readers = ref([])
const selectedReaderId = ref(null)

const readerBooksReport = ref(null)
const overdueReport = ref(null)
const rareReport = ref(null)
const under20Report = ref(null)
const educationReport = ref(null)
const monthlyReport = ref(null)

const monthlyParams = reactive({
  year: 2026,
  month: 12,
})

const yearOptions = [2024, 2025, 2026, 2027]
const monthOptions = [
  { title: 'Январь (01)', value: 1 },
  { title: 'Февраль (02)', value: 2 },
  { title: 'Март (03)', value: 3 },
  { title: 'Апрель (04)', value: 4 },
  { title: 'Май (05)', value: 5 },
  { title: 'Июнь (06)', value: 6 },
  { title: 'Июль (07)', value: 7 },
  { title: 'Август (08)', value: 8 },
  { title: 'Сентябрь (09)', value: 9 },
  { title: 'Октябрь (10)', value: 10 },
  { title: 'Ноябрь (11)', value: 11 },
  { title: 'Декабрь (12)', value: 12 },
]

const readerBooksHeaders = [
  { title: 'Книга', key: 'book_title', sortable: true },
  { title: 'Шифр', key: 'book_cipher', sortable: true },
  { title: 'Инв. №', key: 'inventory_number', sortable: true },
  { title: 'Зал', key: 'hall_number', sortable: true },
  { title: 'Дата выдачи', key: 'issued_at', sortable: true },
]

const overdueHeaders = [
  { title: 'Билет', key: 'ticket_number', sortable: true },
  { title: 'Читатель', key: 'reader_name', sortable: true },
  { title: 'Книга', key: 'book_title', sortable: true },
  { title: 'Инв. №', key: 'inventory_number', sortable: true },
  { title: 'Зал', key: 'hall_number', sortable: true },
  { title: 'Дата выдачи', key: 'issued_at', sortable: true },
]

const rareHeaders = [
  { title: 'Книга', key: 'book_title', sortable: true },
  { title: 'Шифр', key: 'book_cipher', sortable: true },
  { title: 'Инв. №', key: 'inventory_number', sortable: true },
  { title: 'В библиотеке', key: 'total_copies_in_library', sortable: true, align: 'center' },
  { title: 'У кого на руках', key: 'reader_name', sortable: true },
  { title: 'Дата выдачи', key: 'issued_at', sortable: true },
]

const under20Headers = [
  { title: 'Билет', key: 'ticket_number', sortable: true },
  { title: 'ФИО', key: 'full_name', sortable: true },
  { title: 'Дата рождения', key: 'birth_date', sortable: true },
  { title: 'Возраст', key: 'age', sortable: false },
]

const readerSelectItems = computed(() =>
  readers.value.map((r) => ({
    value: r.id,
    title: `${r.ticket_number} — ${r.user_full_name || r.username}`,
    subtitle: r.current_hall
      ? `Зал №${r.current_hall.number} — ${r.current_hall.name}`
      : 'Без зала',
    isActive: r.is_active,
  })),
)

const educationBreakdownRows = computed(() => {
  const ed = educationReport.value?.education || {}
  return [
    {
      key: 'primary',
      label: ed.primary?.label || 'Начальное',
      count: ed.primary?.count ?? 0,
      percent: ed.primary?.percent ?? 0,
      color: 'amber-darken-2',
    },
    {
      key: 'secondary',
      label: ed.secondary?.label || 'Среднее',
      count: ed.secondary?.count ?? 0,
      percent: ed.secondary?.percent ?? 0,
      color: 'teal',
    },
    {
      key: 'higher',
      label: ed.higher?.label || 'Высшее',
      count: ed.higher?.count ?? 0,
      percent: ed.higher?.percent ?? 0,
      color: 'primary',
    },
  ]
})

const monthlyHallsList = computed(() => monthlyReport.value?.daily?.[0]?.halls || [])

// Динамические колонки по каждому залу из ежедневного снимка месячного отчёта
const monthlyHeaders = computed(() => {
  const base = [
    { title: 'Дата', key: 'date', sortable: true },
    { title: 'Всего книг', key: 'total_books', sortable: true, align: 'center' },
    { title: 'Всего читателей', key: 'total_readers', sortable: true, align: 'center' },
  ]
  for (const h of monthlyHallsList.value) {
    base.push({
      title: `Зал №${h.hall_number} (${h.hall_name})`,
      key: `hall_${h.hall_id}`,
      sortable: false,
      align: 'center',
    })
  }
  return base
})

// Плоское представление ежедневных данных для v-data-table (книги и читатели по каждому залу)
const monthlyDailyRows = computed(() =>
  (monthlyReport.value?.daily || []).map((day) => {
    const row = {
      date: day.date,
      total_books: day.total_books,
      total_readers: day.total_readers,
    }
    for (const h of day.halls || []) {
      row[`hall_${h.hall_id}_books`] = h.books_count
      row[`hall_${h.hall_id}_readers`] = h.readers_count
    }
    return row
  }),
)

function normalizeList(data) {
  return Array.isArray(data) ? data : data?.results || []
}

function monthName(m) {
  const found = monthOptions.find((opt) => opt.value === m)
  return found ? found.title.split(' ')[0] : String(m)
}

function formatDate(val) {
  if (!val) return '—'
  const date = new Date(val)
  if (Number.isNaN(date.getTime())) return val
  return date.toLocaleDateString('ru-RU')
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

function daysSince(val) {
  if (!val) return 0
  const diffMs = Date.now() - new Date(val).getTime()
  return Math.max(0, Math.floor(diffMs / (1000 * 60 * 60 * 24)))
}

function computeAge(birthDateStr, asOfStr) {
  if (!birthDateStr) return '—'
  const birth = new Date(birthDateStr)
  const refDate = asOfStr ? new Date(asOfStr) : new Date()
  if (Number.isNaN(birth.getTime()) || Number.isNaN(refDate.getTime())) return '—'
  let age = refDate.getFullYear() - birth.getFullYear()
  const mDiff = refDate.getMonth() - birth.getMonth()
  if (mDiff < 0 || (mDiff === 0 && refDate.getDate() < birth.getDate())) {
    age -= 1
  }
  return age
}

async function loadReaders() {
  loadingReaders.value = true
  try {
    const { data } = await getReaders()
    readers.value = normalizeList(data)
    if (!selectedReaderId.value && readers.value.length > 0) {
      const firstActive = readers.value.find((r) => r.is_active) || readers.value[0]
      selectedReaderId.value = firstActive.id
      await loadReaderBooks()
    }
  } catch (err) {
    notify.error(err)
  } finally {
    loadingReaders.value = false
  }
}

// Выборка 1: книги на руках у выбранного читателя
async function loadReaderBooks() {
  if (!selectedReaderId.value) {
    readerBooksReport.value = null
    return
  }
  loading.readerBooks = true
  try {
    const { data } = await getReaderBooksReport(selectedReaderId.value)
    readerBooksReport.value = data
  } catch (err) {
    notify.error(err)
  } finally {
    loading.readerBooks = false
  }
}

// Выборка 2: должники, взявшие книгу более календарного месяца назад
async function loadOverdue() {
  loading.overdue = true
  try {
    const { data } = await getOverdueReadersReport()
    overdueReport.value = data
  } catch (err) {
    notify.error(err)
  } finally {
    loading.overdue = false
  }
}

// Выборка 3: держатели редких книг (≤ 2 активных экземпляров в библиотеке)
async function loadRare() {
  loading.rare = true
  try {
    const { data } = await getRareBookHoldersReport()
    rareReport.value = data
  } catch (err) {
    notify.error(err)
  } finally {
    loading.rare = false
  }
}

// Выборка 4: активные читатели младше 20 лет
async function loadUnder20() {
  loading.under20 = true
  try {
    const { data } = await getReadersUnder20Report()
    under20Report.value = data
  } catch (err) {
    notify.error(err)
  } finally {
    loading.under20 = false
  }
}

// Выборка 5: статистика по уровню образования и доле читателей с учёной степенью
async function loadEducation() {
  loading.education = true
  try {
    const { data } = await getEducationStatsReport()
    educationReport.value = data
  } catch (err) {
    notify.error(err)
  } finally {
    loading.education = false
  }
}

// Месячный отчёт: новые регистрации и ежедневные снимки фонда/читателей по залам
async function loadMonthly() {
  loading.monthly = true
  try {
    const { data } = await getMonthlyReport(monthlyParams.year, monthlyParams.month)
    monthlyReport.value = data
  } catch (err) {
    notify.error(err)
  } finally {
    loading.monthly = false
  }
}

// Отложенная загрузка данных при первом открытии каждой вкладки
watch(activeTab, (tab) => {
  if (tab === 'overdue' && !overdueReport.value) loadOverdue()
  if (tab === 'rare' && !rareReport.value) loadRare()
  if (tab === 'under-20' && !under20Report.value) loadUnder20()
  if (tab === 'education' && !educationReport.value) loadEducation()
  if (tab === 'monthly' && !monthlyReport.value) loadMonthly()
})

onMounted(() => {
  loadReaders()
})
</script>
