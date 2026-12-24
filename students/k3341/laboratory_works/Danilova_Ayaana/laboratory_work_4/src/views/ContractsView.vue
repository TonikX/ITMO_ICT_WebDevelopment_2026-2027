<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { contracts, employees } from '@/api/resources'
import CrudPage from '@/components/CrudPage.vue'
import FormField from '@/components/FormField.vue'
import { useRequest } from '@/composables/useRequest'
import { choices, CONTRACT_STATUSES, date, employeeName, money, optionLabel } from '@/presentation'
import type { Contract, Employee } from '@/types/api'
import type { Column } from '@/types/ui'

type Draft = Omit<Contract, 'id' | 'status' | 'signed_on'> & { status: string; signed_on: string }
const STATUSES = choices(CONTRACT_STATUSES)
const options = useRequest<Employee[]>()
const { loading, error } = options
const managers = computed(() =>
  (options.data.value ?? []).map((row) => ({ title: employeeName(row), value: row.id })),
)
const filters = computed(() => [
  { key: 'manager', label: 'Менеджер', options: managers.value },
  { key: 'status', label: 'Статус', options: STATUSES },
  { key: 'signed_on__gte', label: 'Дата подписания с', type: 'date' },
  { key: 'signed_on__lte', label: 'Дата подписания по', type: 'date' },
])
const COLUMNS: Column<Contract>[] = [
  { title: 'Номер', value: (row) => row.number },
  { title: 'Менеджер', value: (row) => optionLabel(managers.value, row.manager) },
  { title: 'Статус', value: (row) => CONTRACT_STATUSES[row.status] },
  { title: 'Дата подписания', value: (row) => date(row.signed_on) },
  { title: 'Гонорар', value: (row) => money(row.royalty) },
]
function loadOptions(): Promise<void> {
  return options.run(() => employees.list({ role: 'manager' }))
}
function toDraft(row?: Contract): Draft {
  return {
    number: row?.number ?? '',
    manager: row?.manager ?? '',
    status: row?.status ?? 'draft',
    royalty: row?.royalty ?? '',
    signed_on: row?.signed_on ?? '',
  }
}
function toPayload(draft: Draft): Omit<Contract, 'id'> {
  return {
    ...draft,
    status: draft.status as Contract['status'],
    signed_on: draft.signed_on || null,
  }
}
onMounted(loadOptions)
</script>

<template>
  <CrudPage
    title="Контракты"
    singular="контракт"
    :resource="contracts"
    :columns="COLUMNS"
    :filters="filters"
    :record-name="(row) => row.number"
    :to-draft="toDraft"
    :to-payload="toPayload"
    :options-loading="loading"
    :options-error="error"
    :retry-options="loadOptions"
  >
    <template #form="{ draft, fields }">
      <div class="form-grid">
        <FormField v-model="draft.number" label="Номер" :errors="fields.number" required />
        <FormField
          v-model="draft.manager"
          label="Менеджер"
          :options="managers"
          :errors="fields.manager"
          required
        />
        <FormField v-model="draft.royalty" label="Гонорар, ₽" :errors="fields.royalty" required />
        <FormField
          v-model="draft.status"
          label="Статус"
          :options="STATUSES"
          :errors="fields.status"
          required
        />
        <FormField
          v-model="draft.signed_on"
          class="full-width"
          label="Дата подписания"
          type="date"
          :errors="fields.signed_on"
          :required="draft.status === 'signed'"
        />
      </div>
      <p class="field-note">
        Сервер может отклонить подписание, если книги ещё нет или кто-то из авторов не подписал
        контракт.
      </p>
    </template>
  </CrudPage>
</template>
