<script setup lang="ts" generic="T extends { id: string }, D extends object">
import { onMounted, reactive, ref, shallowRef } from 'vue'
import type { Filters, Resource } from '@/api/resources'
import { asApiError } from '@/api/http'
import type { ApiError } from '@/types/api'
import type { Column, Option } from '@/types/ui'
import { useRequest } from '@/composables/useRequest'
import ContentState from './ContentState.vue'
import DeleteDialog from './DeleteDialog.vue'
import ErrorAlert from './ErrorAlert.vue'
import FormField from './FormField.vue'
import RecordTable from './RecordTable.vue'

const props = defineProps<{
  title: string
  singular: string
  resource: Resource<T>
  columns: Column<T>[]
  filters: { key: string; label: string; type?: string; options?: Option[] }[]
  recordName: (row: T) => string
  toDraft: (row?: T) => D
  toPayload: (draft: D) => Omit<T, 'id'>
  optionsLoading?: boolean
  optionsError?: ApiError | null
  retryOptions?: () => void
  refreshOptions?: () => Promise<void>
  validateDraft?: (draft: D) => ApiError | null
}>()
defineSlots<{
  form(props: { draft: D; editing: boolean; fields: Record<string, string[]> }): unknown
}>()

const list = useRequest<T[]>()
const { data: rows, loading, error: listError } = list
const search = reactive<Record<string, string>>({})
let appliedFilters: Filters = {}
const draft = shallowRef<D>()
const editing = shallowRef<T>()
const deletion = shallowRef<T>()
const formOpen = ref(false)
const deleteOpen = ref(false)
const saving = ref(false)
const deleting = ref(false)
const saveError = shallowRef<ApiError | null>(null)
const deleteError = shallowRef<ApiError | null>(null)
const notice = ref('')
const showNotice = ref(false)

async function reload(): Promise<void> {
  await list.run(() => props.resource.list(appliedFilters))
}
function find(): void {
  appliedFilters = Object.fromEntries(
    Object.entries(search)
      .map(([key, value]) => [key, value.trim()])
      .filter(([, value]) => value),
  )
  void reload()
}
function reset(): void {
  Object.keys(search).forEach((key) => delete search[key])
  appliedFilters = {}
  void reload()
}
function edit(row?: T): void {
  editing.value = row
  draft.value = reactive(props.toDraft(row)) as D
  saveError.value = null
  formOpen.value = true
}
function confirmDelete(row: T): void {
  deletion.value = row
  deleteError.value = null
  deleteOpen.value = true
}
function announce(message: string): void {
  notice.value = message
  showNotice.value = true
}
async function save(event: PromiseLike<{ valid: boolean }>): Promise<void> {
  if (!draft.value || saving.value) return
  const currentDraft = draft.value
  saving.value = true
  saveError.value = null
  try {
    if (!(await event).valid) return
    saveError.value = props.validateDraft?.(currentDraft) ?? null
    if (saveError.value) return
    const payload = props.toPayload(currentDraft)
    if (editing.value) await props.resource.update(editing.value.id, payload)
    else await props.resource.create(payload)
    formOpen.value = false
    announce('Запись сохранена')
    await Promise.all([reload(), props.refreshOptions?.()])
  } catch (problem) {
    saveError.value = asApiError(problem)
  } finally {
    saving.value = false
  }
}
async function remove(): Promise<void> {
  if (!deletion.value || deleting.value) return
  deleting.value = true
  deleteError.value = null
  try {
    await props.resource.remove(deletion.value.id)
    deleteOpen.value = false
    announce('Запись удалена')
    await Promise.all([reload(), props.refreshOptions?.()])
  } catch (problem) {
    deleteError.value = asApiError(problem)
  } finally {
    deleting.value = false
  }
}
onMounted(reload)
</script>

<template>
  <section class="page">
    <header class="page-header">
      <h1>{{ title }}</h1>
      <v-btn
        color="primary"
        :disabled="loading || optionsLoading || !!optionsError || !!listError || saving || deleting"
        @click="edit()"
      >
        Создать {{ singular }}
      </v-btn>
    </header>

    <v-sheet class="panel" rounded="lg" border>
      <v-form class="filters" novalidate @submit.prevent="find">
        <FormField
          v-for="field in filters"
          :key="field.key"
          :model-value="search[field.key] ?? ''"
          :label="field.label"
          :type="field.type"
          :options="field.options"
          :errors="listError?.fields[field.key]"
          :clearable="!!field.options"
          @update:model-value="search[field.key] = $event"
        />
        <div class="filter-actions">
          <v-btn type="submit" color="primary" variant="tonal" :disabled="loading">Найти</v-btn>
          <v-btn variant="text" :disabled="loading" @click="reset">Сбросить</v-btn>
        </div>
      </v-form>

      <ErrorAlert
        v-if="!listError && optionsError"
        class="mx-4"
        :error="optionsError"
        include-fields
      />
      <v-btn
        v-if="!listError && optionsError && retryOptions"
        class="mb-4 mx-4"
        variant="text"
        @click="retryOptions"
        >Повторить загрузку</v-btn
      >
      <ContentState :loading="loading" :error="listError" :empty="!rows?.length">
        <RecordTable
          :rows="rows ?? []"
          :columns="columns"
          :row-key="(row) => row.id"
          :label="title"
        >
          <template #actions="{ row }">
            <v-btn
              size="small"
              variant="text"
              color="primary"
              :disabled="optionsLoading || !!optionsError"
              :aria-label="'Изменить ' + recordName(row)"
              @click="edit(row)"
              >Изменить</v-btn
            >
            <v-btn
              size="small"
              variant="text"
              color="error"
              :aria-label="'Удалить ' + recordName(row)"
              @click="confirmDelete(row)"
              >Удалить</v-btn
            >
          </template>
        </RecordTable>
      </ContentState>
    </v-sheet>

    <v-dialog
      v-model="formOpen"
      max-width="790"
      :persistent="saving"
      aria-labelledby="record-title"
    >
      <v-card>
        <v-form v-if="draft" :disabled="saving" novalidate @submit.prevent="save">
          <v-card-title id="record-title"
            >{{ editing ? 'Изменить' : 'Создать' }} {{ singular }}</v-card-title
          >
          <v-card-text>
            <ErrorAlert :error="saveError" />
            <slot
              name="form"
              :draft="draft"
              :editing="!!editing"
              :fields="saveError?.fields ?? {}"
            />
          </v-card-text>
          <v-card-actions>
            <v-spacer />
            <v-btn :disabled="saving" @click="formOpen = false">Отмена</v-btn>
            <v-btn type="submit" color="primary" variant="flat" :disabled="saving" :loading="saving"
              >Сохранить изменения</v-btn
            >
          </v-card-actions>
        </v-form>
      </v-card>
    </v-dialog>
    <DeleteDialog
      v-model="deleteOpen"
      :name="deletion ? recordName(deletion) : ''"
      :loading="deleting"
      :error="deleteError"
      @confirm="remove"
    />
    <v-snackbar v-model="showNotice" color="success" :timeout="3500" role="status">{{
      notice
    }}</v-snackbar>
  </section>
</template>
