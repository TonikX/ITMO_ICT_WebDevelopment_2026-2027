<script setup lang="ts">
import { computed, onMounted, reactive } from 'vue'
import * as reports from '@/api/reports'
import { authors, contracts, employees } from '@/api/resources'
import ContentState from '@/components/ContentState.vue'
import ErrorAlert from '@/components/ErrorAlert.vue'
import FormField from '@/components/FormField.vue'
import RecordTable from '@/components/RecordTable.vue'
import ReportSection from '@/components/ReportSection.vue'
import { useRequest } from '@/composables/useRequest'
import {
  choices,
  date,
  EMPTY,
  employeeName,
  money,
  monthName,
  optionLabel,
  personName,
  YES_NO,
} from '@/presentation'
import type {
  Author,
  Book,
  Contract,
  EditorCount,
  Employee,
  ManagerRank,
  MonthlyCount,
  QuarterlyReport,
  QuarterlyTotal,
  ResponsibleEditor,
} from '@/types/api'
import type { Column } from '@/types/ui'

type QuarterlyRow = QuarterlyReport['contracts'][number]
const REPORTS = [
  { id: 'books-by-author', title: 'Книги автора' },
  { id: 'responsible-editors', title: 'Ответственные редакторы' },
  { id: 'editor-counts', title: 'Число редакторов' },
  { id: 'contracts-by-month', title: 'Контракты по месяцам' },
  { id: 'top-managers', title: 'Рейтинг менеджеров' },
  { id: 'quarterly-contracts', title: 'Квартальный отчёт' },
]
const QUARTERS = choices({ 1: 'Первый', 2: 'Второй', 3: 'Третий', 4: 'Четвёртый' })
const now = new Date()
const year = String(now.getFullYear())
const form = reactive({
  author: '',
  year,
  quarterYear: year,
  quarter: String(Math.floor(now.getMonth() / 3) + 1),
  start: '',
  end: '',
  limit: '10',
})

const bookReport = useRequest<Book[]>()
const responsibleReport = useRequest<ResponsibleEditor[]>()
const countsReport = useRequest<EditorCount[]>()
const monthlyReport = useRequest<MonthlyCount[]>()
const managersReport = useRequest<ManagerRank[]>()
const quarterReport = useRequest<QuarterlyReport>()
const lookups = useRequest<[Author[], Employee[], Contract[]]>()
const authorOptions = computed(() =>
  (lookups.data.value?.[0] ?? []).map((row) => ({ title: personName(row), value: row.id })),
)
const employeeOptions = computed(() =>
  (lookups.data.value?.[1] ?? []).map((row) => ({ title: employeeName(row), value: row.id })),
)
const contractOptions = computed(() =>
  (lookups.data.value?.[2] ?? []).map((row) => ({ title: row.number, value: row.id })),
)

const BOOK_COLUMNS: Column<Book>[] = [
  { title: 'Книга', value: (row) => row.title },
  { title: 'ISBN', value: (row) => row.isbn },
  { title: 'Контракт', value: (row) => optionLabel(contractOptions.value, row.contract) },
  { title: 'Страницы', value: (row) => row.pages },
  { title: 'Иллюстрации', value: (row) => (row.illustrated ? YES_NO.true : YES_NO.false) },
  { title: 'Цена', value: (row) => money(row.price) },
  { title: 'Дата публикации', value: (row) => date(row.published_on) },
  {
    title: 'Авторы',
    value: (row) =>
      row.authors
        .map((link) => {
          const share = Number(link.royalty_share).toLocaleString('ru-RU')
          const signature = link.contract_signed ? 'подписал' : 'ожидает подписи'
          return (
            optionLabel(authorOptions.value, link.author) + ' (' + share + '%, ' + signature + ')'
          )
        })
        .join(', ') || EMPTY,
  },
  {
    title: 'Редакторы',
    value: (row) =>
      row.editors
        .map(
          (link) =>
            optionLabel(employeeOptions.value, link.editor) +
            (link.is_responsible ? ' · ответственный' : ''),
        )
        .join(', ') || EMPTY,
  },
]
const RESPONSIBLE_COLUMNS: Column<ResponsibleEditor>[] = [
  { title: 'Книга', value: (row) => row.title },
  {
    title: 'Редактор',
    value: (row) =>
      row.book_editors__editor__last_name + ' ' + row.book_editors__editor__first_name,
  },
]
const COUNT_COLUMNS: Column<EditorCount>[] = [
  { title: 'Книга', value: (row) => row.title },
  { title: 'Количество редакторов', value: (row) => row.editor_count },
]
const MONTH_COLUMNS: Column<MonthlyCount>[] = [
  { title: 'Месяц', value: (row) => monthName(row.month) },
  { title: 'Подписано контрактов', value: (row) => row.count },
]
const MANAGER_COLUMNS: Column<ManagerRank>[] = [
  { title: 'Менеджер', value: (row) => row.manager__last_name + ' ' + row.manager__first_name },
  { title: 'Подписано контрактов', value: (row) => row.contract_count },
]
const TOTAL_COLUMNS: Column<QuarterlyTotal>[] = [
  { title: 'Месяц', value: (row) => monthName(row.month) },
  { title: 'Подписано контрактов', value: (row) => row.contract_count },
  { title: 'Сумма гонораров', value: (row) => money(row.total_royalty) },
  { title: 'Страницы', value: (row) => row.total_pages },
  { title: 'Книги с иллюстрациями', value: (row) => row.illustrated_books },
]
const QUARTER_COLUMNS: Column<QuarterlyRow>[] = [
  { title: 'Контракт', value: (row) => row.contract.number },
  { title: 'Дата подписания', value: (row) => date(row.contract.signed_on) },
  { title: 'Менеджер', value: (row) => optionLabel(employeeOptions.value, row.contract.manager) },
  { title: 'Гонорар', value: (row) => money(row.contract.royalty) },
  { title: 'Книга', value: (row) => row.book?.title ?? EMPTY },
  { title: 'ISBN', value: (row) => row.book?.isbn ?? EMPTY },
  {
    title: 'Авторы',
    value: (row) => row.book?.authors.map((link) => link.name).join(', ') || EMPTY,
  },
  {
    title: 'Редакторы',
    value: (row) =>
      row.book?.editors
        .map((link) => link.name + (link.is_responsible ? ' · ответственный' : ''))
        .join(', ') || EMPTY,
  },
]

function loadLookups(): Promise<void> {
  return lookups.run(() => Promise.all([authors.list(), employees.list(), contracts.list()]))
}
async function submit(
  event: PromiseLike<{ valid: boolean }>,
  action: () => Promise<void>,
): Promise<void> {
  if ((await event).valid) await action()
}
onMounted(() => {
  void loadLookups()
  void responsibleReport.run(reports.responsibleEditors)
  void countsReport.run(reports.editorCounts)
})
</script>

<template>
  <section class="page">
    <header class="page-header"><h1>Отчёты</h1></header>
    <nav class="report-nav" aria-label="Отчёты">
      <a v-for="report in REPORTS" :key="report.id" :href="'#' + report.id">{{ report.title }}</a>
    </nav>

    <ReportSection
      id="books-by-author"
      title="Книги автора"
      :loading="bookReport.loading.value || lookups.loading.value"
      :error="bookReport.error.value"
      :attempted="!!bookReport.data.value"
      :empty="!bookReport.data.value?.length"
    >
      <template #parameters>
        <ErrorAlert :error="lookups.error.value" include-fields />
        <v-btn v-if="lookups.error.value" variant="text" color="primary" @click="loadLookups"
          >Повторить загрузку</v-btn
        >
        <v-form
          class="filters"
          novalidate
          @submit.prevent="
            submit($event, () => bookReport.run(() => reports.booksByAuthor(form.author)))
          "
        >
          <FormField
            v-model="form.author"
            label="Автор"
            :options="authorOptions"
            :errors="bookReport.error.value?.fields.author_id"
            :disabled="lookups.loading.value || !!lookups.error.value"
            required
          />
          <div class="filter-actions">
            <v-btn
              type="submit"
              color="primary"
              variant="tonal"
              :disabled="!authorOptions.length || bookReport.loading.value"
              >Показать книги</v-btn
            >
          </div>
        </v-form>
      </template>
      <RecordTable
        :rows="bookReport.data.value ?? []"
        :columns="BOOK_COLUMNS"
        :row-key="(row) => row.id"
        label="Книги автора"
      />
    </ReportSection>

    <ReportSection
      id="responsible-editors"
      title="Ответственные редакторы по книгам"
      :loading="responsibleReport.loading.value"
      :error="responsibleReport.error.value"
      :attempted="!!responsibleReport.data.value"
      :empty="!responsibleReport.data.value?.length"
    >
      <RecordTable
        :rows="responsibleReport.data.value ?? []"
        :columns="RESPONSIBLE_COLUMNS"
        :row-key="(row) => row.id"
        label="Ответственные редакторы по книгам"
      />
    </ReportSection>

    <ReportSection
      id="editor-counts"
      title="Количество редакторов по книгам"
      :loading="countsReport.loading.value"
      :error="countsReport.error.value"
      :attempted="!!countsReport.data.value"
      :empty="!countsReport.data.value?.length"
    >
      <RecordTable
        :rows="countsReport.data.value ?? []"
        :columns="COUNT_COLUMNS"
        :row-key="(row) => row.id"
        label="Количество редакторов по книгам"
      />
    </ReportSection>

    <ReportSection
      id="contracts-by-month"
      title="Подписанные контракты по месяцам"
      :loading="monthlyReport.loading.value"
      :error="monthlyReport.error.value"
      :attempted="!!monthlyReport.data.value"
      :empty="!monthlyReport.data.value?.length"
    >
      <template #parameters>
        <v-form
          class="filters"
          novalidate
          @submit.prevent="
            submit($event, () => monthlyReport.run(() => reports.contractsByMonth(form.year)))
          "
        >
          <FormField
            v-model="form.year"
            label="Год"
            type="number"
            :errors="monthlyReport.error.value?.fields.year"
            required
          />
          <div class="filter-actions">
            <v-btn
              type="submit"
              color="primary"
              variant="tonal"
              :disabled="monthlyReport.loading.value"
              >Показать по месяцам</v-btn
            >
          </div>
        </v-form>
      </template>
      <RecordTable
        :rows="monthlyReport.data.value ?? []"
        :columns="MONTH_COLUMNS"
        :row-key="(row) => row.month"
        label="Подписанные контракты по месяцам"
      />
    </ReportSection>

    <ReportSection
      id="top-managers"
      title="Рейтинг менеджеров по числу контрактов"
      :loading="managersReport.loading.value"
      :error="managersReport.error.value"
      :attempted="!!managersReport.data.value"
      :empty="!managersReport.data.value?.length"
    >
      <template #parameters>
        <v-form
          class="filters"
          novalidate
          @submit.prevent="
            submit($event, () =>
              managersReport.run(() => reports.topManagers(form.start, form.end, form.limit)),
            )
          "
        >
          <FormField
            v-model="form.start"
            label="Дата с"
            type="date"
            :errors="managersReport.error.value?.fields.start"
            required
          />
          <FormField
            v-model="form.end"
            label="Дата по"
            type="date"
            :errors="managersReport.error.value?.fields.end"
            required
          />
          <FormField
            v-model="form.limit"
            label="Число менеджеров"
            type="number"
            :errors="managersReport.error.value?.fields.limit"
          />
          <div class="filter-actions">
            <v-btn
              type="submit"
              color="primary"
              variant="tonal"
              :disabled="managersReport.loading.value"
              >Показать рейтинг</v-btn
            >
          </div>
        </v-form>
      </template>
      <RecordTable
        :rows="managersReport.data.value ?? []"
        :columns="MANAGER_COLUMNS"
        :row-key="(row) => row.manager_id"
        label="Рейтинг менеджеров"
      />
    </ReportSection>

    <ReportSection
      id="quarterly-contracts"
      title="Квартальный отчёт по контрактам"
      :loading="quarterReport.loading.value"
      :error="quarterReport.error.value"
      :attempted="!!quarterReport.data.value"
    >
      <template #parameters>
        <v-form
          class="filters"
          novalidate
          @submit.prevent="
            submit($event, () =>
              quarterReport.run(() => reports.quarterlyContracts(form.quarterYear, form.quarter)),
            )
          "
        >
          <FormField
            v-model="form.quarterYear"
            label="Год"
            type="number"
            :errors="quarterReport.error.value?.fields.year"
            required
          />
          <FormField
            v-model="form.quarter"
            label="Квартал"
            :options="QUARTERS"
            :errors="quarterReport.error.value?.fields.quarter"
            required
          />
          <div class="filter-actions">
            <v-btn
              type="submit"
              color="primary"
              variant="tonal"
              :disabled="quarterReport.loading.value"
              >Показать за квартал</v-btn
            >
          </div>
        </v-form>
      </template>
      <template v-if="quarterReport.data.value">
        <h3>Итоги по месяцам</h3>
        <RecordTable
          :rows="quarterReport.data.value.monthly_totals"
          :columns="TOTAL_COLUMNS"
          :row-key="(row) => row.month"
          label="Итоги по месяцам"
        />
        <h3>Контракты и книги</h3>
        <ContentState :empty="!quarterReport.data.value.contracts.length">
          <RecordTable
            :rows="quarterReport.data.value.contracts"
            :columns="QUARTER_COLUMNS"
            :row-key="(row) => row.contract.id"
            label="Контракты и книги"
          />
        </ContentState>
      </template>
    </ReportSection>
  </section>
</template>
