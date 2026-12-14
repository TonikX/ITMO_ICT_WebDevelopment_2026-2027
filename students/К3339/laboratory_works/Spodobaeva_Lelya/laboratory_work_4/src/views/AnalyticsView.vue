<script>
import { VAutocomplete, VDataTable, VTab, VTabs } from 'vuetify/components'
import { api, apiError, tokenConfig } from '../api.js'
import LibraryPage from '../components/LibraryPage.vue'
import { formatDate, readerLabel } from '../libraryPage.js'

const queries = [
  { id: 'reader', title: 'Книги читателя', heading: 'Книги, закреплённые за читателем' },
  { id: 'overdue', title: 'Выдачи старше месяца', heading: 'Невозвращённые выдачи старше месяца', path: 'overdue-loans' },
  { id: 'rare', title: 'Редкие книги', heading: 'Выдачи книг с двумя экземплярами или меньше', path: 'rare-books' },
  { id: 'age', title: 'Младше 20 лет', heading: 'Зарегистрированные читатели младше 20 лет', path: 'readers-under-20' },
  { id: 'education', title: 'Образование', heading: 'Образование и учёная степень', path: 'education' },
]

const loanHeaders = [
  { title: 'Книга', key: 'title' },
  { title: 'Шифр', key: 'bookCode' },
  { title: 'Экземпляр', key: 'inventory_number' },
  { title: 'Дата выдачи', key: 'issued_at' },
]

const educationLabels = {
  primary: 'Начальное образование', secondary: 'Среднее образование',
  higher: 'Высшее образование', degree: 'Учёная степень',
}
const percentFormat = new Intl.NumberFormat('ru-RU', { maximumFractionDigits: 2 })

export default {
  components: { LibraryPage, VAutocomplete, VDataTable, VTab, VTabs },
  data() {
    return {
      queries, tab: 'reader', readers: [], readerId: null, readersLoading: true, readersError: '',
      result: null, loading: false, error: '', requestId: 0,
    }
  },
  computed: {
    query() {
      return this.queries.find(({ id }) => id === this.tab)
    },
    headers() {
      return this.tab === 'reader' ? loanHeaders : [{ title: 'Читатель', key: 'reader' }, ...loanHeaders]
    },
    loanRows() {
      if (!this.result || !['reader', 'overdue', 'rare'].includes(this.tab)) return []
      const loans = this.tab === 'reader' ? this.result : this.result.flatMap((reader) =>
        reader.loans.map((loan) => ({ ...loan, reader: readerLabel(reader) })))
      return loans.map((loan) => ({ ...loan, title: loan.book.title, bookCode: loan.book.book_code }))
    },
    education() {
      if (!this.result || this.tab !== 'education') return []
      return Object.entries(educationLabels).map(([id, label]) => ({
        id, label, ...this.result.categories[id],
      }))
    },
    noLoansText() {
      if (this.tab === 'reader') return 'У читателя нет действующих выдач.'
      if (this.tab === 'overdue') return 'Невозвращённых выдач старше месяца нет.'
      return 'Действующих выдач редких книг нет.'
    },
  },
  watch: {
    tab() {
      this.loadResult()
    },
    readerId() {
      if (this.tab === 'reader') this.loadResult()
    },
  },
  mounted() {
    this.loadReaders()
  },
  methods: {
    readerLabel,
    formatDate,
    formatPercent(value) {
      return percentFormat.format(value) + ' %'
    },
    async loadReaders() {
      this.readersLoading = true
      this.readersError = ''
      try {
        const { data } = await api.get('/api/readers/', tokenConfig())
        this.readers = data
      } catch (error) {
        this.readersError = apiError(error)
      } finally {
        this.readersLoading = false
      }
    },
    async loadResult() {
      const requestId = ++this.requestId
      this.result = null
      this.error = ''
      this.loading = false
      if (this.tab === 'reader' && !this.readerId) return
      const path = this.tab === 'reader' ? 'readers/' + this.readerId + '/books' : this.query.path
      this.loading = true
      try {
        const { data } = await api.get('/api/analytics/' + path + '/', tokenConfig())
        if (requestId === this.requestId) this.result = data
      } catch (error) {
        if (requestId === this.requestId) this.error = apiError(error)
      } finally {
        if (requestId === this.requestId) this.loading = false
      }
    },
  },
}
</script>

<template>
  <library-page title="Аналитика" :loading="readersLoading" :error="readersError" @retry="loadReaders">
    <v-tabs v-model="tab" class="mb-5" color="primary" aria-label="Аналитические запросы">
      <v-tab v-for="item in queries" :key="item.id" :value="item.id" class="action">{{ item.title }}</v-tab>
    </v-tabs>
    <h2 class="catalog-subhead mb-4">{{ query.heading }}</h2>

    <div v-if="tab === 'reader'" class="catalog-filters">
      <v-autocomplete v-model="readerId" :items="readers" :item-title="readerLabel" item-value="id"
        label="Читатель по ФИО или номеру билета" class="catalog-search"
        variant="outlined" density="comfortable" clearable hide-details no-data-text="Читатели не найдены." />
    </div>

    <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка результатов" />
    <v-alert v-else-if="error" type="error" variant="tonal" role="alert">
      {{ error }}
      <template #append><v-btn class="action" variant="text" @click="loadResult">Повторить</v-btn></template>
    </v-alert>

    <template v-else-if="result !== null">
      <v-data-table v-if="['reader', 'overdue', 'rare'].includes(tab)" :headers="headers" :items="loanRows"
        class="catalog-table rounded-lg" :items-per-page="10" :no-data-text="noLoansText" :aria-label="query.heading">
        <template #item.issued_at="{ item }">{{ formatDate(item.issued_at) }}</template>
      </v-data-table>
      <v-card v-else-if="tab === 'age'" class="panel analytics-age pa-5" rounded="lg">
        <p class="analytics-value">{{ result.count }}</p>
      </v-card>
      <template v-else>
        <p v-if="result.total === 0" role="status">Зарегистрированных читателей нет.</p>
        <template v-else>
          <p class="analytics-muted mb-3">Зарегистрированных читателей — {{ result.total }}</p>
          <v-row>
            <v-col v-for="item in education" :key="item.id" cols="12" sm="6" lg="3">
              <v-card class="panel pa-5 h-100" rounded="lg">
                <h3 class="catalog-subhead mb-2">{{ item.label }}</h3>
                <p class="analytics-value">{{ formatPercent(item.percent) }}</p>
                <p class="analytics-muted mt-2">Читателей — {{ item.count }}</p>
              </v-card>
            </v-col>
          </v-row>
          <p class="analytics-muted mt-4">Учёная степень учитывается отдельно от уровня образования.</p>
        </template>
      </template>
    </template>
    <p v-else-if="tab === 'reader'" class="analytics-muted">
      {{ readers.length ? 'Выберите читателя для просмотра действующих выдач.' : 'В библиотеке пока нет читателей.' }}
    </p>
  </library-page>
</template>

<style scoped>
.analytics-age { max-width: 260px; }
.analytics-value { color: var(--ink); font-size: 1.8rem; font-weight: 730; line-height: 1.2; }
.analytics-muted { color: var(--muted); }
</style>
