<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { authors, books, contracts, employees } from '@/api/resources'
import CrudPage from '@/components/CrudPage.vue'
import FormField from '@/components/FormField.vue'
import { useRequest } from '@/composables/useRequest'
import { choices, date, employeeName, money, optionLabel, personName, YES_NO } from '@/presentation'
import type { ApiError, Author, Book, BookAuthor, Contract, Employee } from '@/types/api'
import type { Column, Option } from '@/types/ui'

type AuthorDraft = Omit<BookAuthor, 'position'> & { key: string }
type EditorDraft = { key: string; editor: string }
type Draft = Omit<Book, 'id' | 'pages' | 'published_on' | 'authors' | 'editors'> & {
  pages: string
  published_on: string
  authors: AuthorDraft[]
  editors: EditorDraft[]
  responsibleKey: string
}

let nextKey = 0
const options = useRequest<[Contract[], Author[], Employee[], Book[]]>()
const { loading, error } = options
const contractOptions = computed(() =>
  (options.data.value?.[0] ?? []).map((row) => ({ title: row.number, value: row.id })),
)
const authorOptions = computed(() =>
  (options.data.value?.[1] ?? []).map((row) => ({ title: personName(row), value: row.id })),
)
const editorOptions = computed(() =>
  (options.data.value?.[2] ?? []).map((row) => ({ title: employeeName(row), value: row.id })),
)
const occupiedContracts = computed(
  () => new Set((options.data.value?.[3] ?? []).map((row) => row.contract)),
)
const availableContracts = computed(() =>
  contractOptions.value.map((option) => {
    const disabled = occupiedContracts.value.has(option.value)
    return { ...option, props: { disabled, 'aria-disabled': disabled } }
  }),
)
const filters = computed(() => [
  { key: 'isbn', label: 'ISBN' },
  { key: 'title__icontains', label: 'Название' },
  { key: 'illustrated', label: 'Иллюстрации', options: choices(YES_NO) },
  { key: 'contract', label: 'Контракт', options: contractOptions.value },
])
const COLUMNS: Column<Book>[] = [
  { title: 'Название', value: (row) => row.title },
  { title: 'ISBN', value: (row) => row.isbn },
  { title: 'Контракт', value: (row) => optionLabel(contractOptions.value, row.contract) },
  { title: 'Страницы', value: (row) => row.pages },
  { title: 'Иллюстрации', value: (row) => (row.illustrated ? YES_NO.true : YES_NO.false) },
  { title: 'Цена', value: (row) => money(row.price) },
  { title: 'Дата публикации', value: (row) => date(row.published_on) },
]

function loadOptions(): Promise<void> {
  return options.run(() =>
    Promise.all([
      contracts.list(),
      authors.list(),
      employees.list({ role: 'editor' }),
      books.list(),
    ]),
  )
}
function authorDraft(author?: BookAuthor): AuthorDraft {
  return {
    key: String(++nextKey),
    author: author?.author ?? '',
    royalty_share: author?.royalty_share ?? '',
    contract_signed: author?.contract_signed ?? false,
  }
}
function editorDraft(editor = ''): EditorDraft {
  return { key: String(++nextKey), editor }
}
function toDraft(row?: Book): Draft {
  const editors = row?.editors.map((editor) => editorDraft(editor.editor)) ?? [editorDraft()]
  const responsibleIndex = row?.editors.findIndex((editor) => editor.is_responsible) ?? -1
  return {
    contract: row?.contract ?? '',
    isbn: row?.isbn ?? '',
    title: row?.title ?? '',
    pages: row ? String(row.pages) : '',
    illustrated: row?.illustrated ?? false,
    price: row?.price ?? '',
    published_on: row?.published_on ?? '',
    authors: row
      ? [...row.authors].sort((a, b) => a.position - b.position).map(authorDraft)
      : [authorDraft()],
    editors,
    responsibleKey: editors[responsibleIndex]?.key ?? '',
  }
}
function responsibleOptions(draft: Draft): Option[] {
  return draft.editors
    .filter((row) => row.editor)
    .map((row) => ({
      title: optionLabel(editorOptions.value, row.editor),
      value: row.key,
    }))
}
function removeEditor(draft: Draft, index: number): void {
  if (draft.editors[index]?.key === draft.responsibleKey) draft.responsibleKey = ''
  draft.editors.splice(index, 1)
}
function validateDraft(draft: Draft): ApiError | null {
  const fields: ApiError['fields'] = {}
  if (!draft.authors.length) fields.authors = ['Добавьте хотя бы одного автора.']
  if (!draft.editors.length) fields.editors = ['Добавьте хотя бы одного редактора.']
  return Object.keys(fields).length ? { message: '', fields } : null
}
function toPayload(draft: Draft): Omit<Book, 'id'> {
  return {
    contract: draft.contract,
    isbn: draft.isbn,
    title: draft.title,
    pages: Number(draft.pages),
    illustrated: draft.illustrated,
    price: draft.price,
    published_on: draft.published_on || null,
    authors: draft.authors.map((row, index) => ({
      author: row.author,
      position: index + 1,
      royalty_share: row.royalty_share,
      contract_signed: row.contract_signed,
    })),
    editors: draft.editors.map((row) => ({
      editor: row.editor,
      is_responsible: row.key === draft.responsibleKey,
    })),
  }
}
onMounted(loadOptions)
</script>

<template>
  <CrudPage
    title="Книги"
    singular="книгу"
    :resource="books"
    :columns="COLUMNS"
    :filters="filters"
    :record-name="(row) => row.title"
    :to-draft="toDraft"
    :to-payload="toPayload"
    :validate-draft="validateDraft"
    :options-loading="loading"
    :options-error="error"
    :retry-options="loadOptions"
    :refresh-options="loadOptions"
  >
    <template #form="{ draft, editing, fields }">
      <div class="form-grid">
        <FormField v-model="draft.title" label="Название" :errors="fields.title" required />
        <FormField v-model="draft.isbn" label="ISBN" :errors="fields.isbn" required />
        <FormField
          v-model="draft.contract"
          label="Контракт"
          :options="editing ? contractOptions : availableContracts"
          :errors="fields.contract"
          :disabled="editing"
          required
        />
        <FormField
          v-model="draft.pages"
          label="Количество страниц"
          type="number"
          :errors="fields.pages"
          required
        />
        <FormField v-model="draft.price" label="Цена, ₽" :errors="fields.price" required />
        <FormField
          v-model="draft.published_on"
          label="Дата публикации"
          type="date"
          :errors="fields.published_on"
        />
        <v-checkbox
          v-model="draft.illustrated"
          label="Есть иллюстрации"
          :error-messages="fields.illustrated"
        />
      </div>

      <section class="nested-section">
        <h2>Авторы</h2>
        <p class="field-note">Доли должны в сумме давать 100% и идти от большей к меньшей.</p>
        <p
          v-for="message in [
            ...(fields.authors ?? []),
            ...(fields['authors.non_field_errors'] ?? []),
          ]"
          :key="message"
          class="field-error"
          role="alert"
        >
          {{ message }}
        </p>
        <fieldset v-for="(row, index) in draft.authors" :key="row.key" class="nested-row">
          <legend>Автор {{ index + 1 }}</legend>
          <div class="form-grid">
            <FormField
              v-model="row.author"
              label="Автор"
              :options="authorOptions"
              :errors="fields['authors.' + index + '.author']"
              required
            />
            <FormField
              v-model="row.royalty_share"
              label="Доля гонорара, %"
              :errors="fields['authors.' + index + '.royalty_share']"
              required
            />
            <v-checkbox
              v-model="row.contract_signed"
              label="Контракт подписан"
              :error-messages="fields['authors.' + index + '.contract_signed']"
            />
            <p
              v-for="message in fields['authors.' + index + '.position']"
              :key="message"
              class="field-error"
              role="alert"
            >
              {{ message }}
            </p>
          </div>
          <v-btn variant="text" color="error" size="small" @click="draft.authors.splice(index, 1)"
            >Убрать автора</v-btn
          >
        </fieldset>
        <v-btn variant="tonal" color="primary" @click="draft.authors.push(authorDraft())"
          >Добавить автора</v-btn
        >
      </section>

      <section class="nested-section">
        <h2>Редакторы</h2>
        <p
          v-for="message in [
            ...(fields.editors ?? []),
            ...(fields['editors.non_field_errors'] ?? []),
          ]"
          :key="message"
          class="field-error"
          role="alert"
        >
          {{ message }}
        </p>
        <fieldset v-for="(row, index) in draft.editors" :key="row.key" class="nested-row">
          <legend>Редактор {{ index + 1 }}</legend>
          <FormField
            v-model="row.editor"
            label="Редактор"
            :options="editorOptions"
            :errors="fields['editors.' + index + '.editor']"
            required
          />
          <v-btn variant="text" color="error" size="small" @click="removeEditor(draft, index)"
            >Убрать редактора</v-btn
          >
        </fieldset>
        <v-btn variant="tonal" color="primary" @click="draft.editors.push(editorDraft())"
          >Добавить редактора</v-btn
        >
        <FormField
          v-model="draft.responsibleKey"
          class="mt-4"
          label="Ответственный редактор"
          :options="responsibleOptions(draft)"
          required
        />
      </section>
    </template>
  </CrudPage>
</template>
