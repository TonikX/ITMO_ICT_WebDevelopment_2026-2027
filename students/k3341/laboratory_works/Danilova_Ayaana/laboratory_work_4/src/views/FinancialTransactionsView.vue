<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { contracts, orders, transactions } from '@/api/resources'
import CrudPage from '@/components/CrudPage.vue'
import FormField from '@/components/FormField.vue'
import { useRequest } from '@/composables/useRequest'
import { choices, date, EMPTY, money, optionLabel, TRANSACTION_TYPES } from '@/presentation'
import type { Contract, FinancialTransaction, Order } from '@/types/api'
import type { Column } from '@/types/ui'

type Draft = Omit<FinancialTransaction, 'id' | 'type' | 'contract' | 'order'> & {
  parent: string
  type: string
  contract: string
  order: string
}

const TYPES = choices(TRANSACTION_TYPES)
const options = useRequest<[Contract[], Order[]]>()
const { loading, error } = options
const contractOptions = computed(() =>
  (options.data.value?.[0] ?? []).map((row) => ({ title: row.number, value: row.id })),
)
const orderOptions = computed(() =>
  (options.data.value?.[1] ?? []).map((row) => ({ title: row.number, value: row.id })),
)
const filters = computed(() => [
  { key: 'type', label: 'Тип', options: TYPES },
  { key: 'contract', label: 'Контракт', options: contractOptions.value },
  { key: 'order', label: 'Заказ', options: orderOptions.value },
  { key: 'transacted_on__gte', label: 'Дата с', type: 'date' },
  { key: 'transacted_on__lte', label: 'Дата по', type: 'date' },
])
const COLUMNS: Column<FinancialTransaction>[] = [
  { title: 'Дата', value: (row) => date(row.transacted_on) },
  { title: 'Тип', value: (row) => TRANSACTION_TYPES[row.type] },
  { title: 'Контракт', value: (row) => optionLabel(contractOptions.value, row.contract) },
  { title: 'Заказ', value: (row) => optionLabel(orderOptions.value, row.order) },
  { title: 'Сумма', value: (row) => money(row.amount) },
  { title: 'Описание', value: (row) => row.description || EMPTY },
]
function loadOptions(): Promise<void> {
  return options.run(() => Promise.all([contracts.list(), orders.list()]))
}
function recordName(row: FinancialTransaction): string {
  return [TRANSACTION_TYPES[row.type], money(row.amount), date(row.transacted_on)].join(', ')
}
function toDraft(row?: FinancialTransaction): Draft {
  return {
    parent: row?.order ? 'order' : 'contract',
    contract: row?.contract ?? '',
    order: row?.order ?? '',
    transacted_on: row?.transacted_on ?? '',
    type: row?.type ?? 'income',
    amount: row?.amount ?? '',
    description: row?.description ?? '',
  }
}
function toPayload({
  parent,
  contract,
  order,
  type,
  ...fields
}: Draft): Omit<FinancialTransaction, 'id'> {
  return {
    ...fields,
    type: type as FinancialTransaction['type'],
    contract: parent === 'contract' ? contract : null,
    order: parent === 'order' ? order : null,
  }
}
onMounted(loadOptions)
</script>

<template>
  <CrudPage
    title="Финансовые транзакции"
    singular="транзакцию"
    :resource="transactions"
    :columns="COLUMNS"
    :filters="filters"
    :record-name="recordName"
    :to-draft="toDraft"
    :to-payload="toPayload"
    :options-loading="loading"
    :options-error="error"
    :retry-options="loadOptions"
  >
    <template #form="{ draft, fields }">
      <div class="form-grid">
        <div class="full-width mb-3">
          <v-btn-toggle
            v-model="draft.parent"
            mandatory
            color="primary"
            variant="outlined"
            aria-label="Основание транзакции"
          >
            <v-btn value="contract" type="button">Контракт</v-btn>
            <v-btn value="order" type="button">Заказ</v-btn>
          </v-btn-toggle>
        </div>
        <FormField
          v-if="draft.parent === 'contract'"
          v-model="draft.contract"
          label="Контракт"
          :options="contractOptions"
          :errors="fields.contract"
          required
        />
        <FormField
          v-else
          v-model="draft.order"
          label="Заказ"
          :options="orderOptions"
          :errors="fields.order"
          required
        />
        <FormField
          v-model="draft.transacted_on"
          label="Дата транзакции"
          type="date"
          :errors="fields.transacted_on"
          required
        />
        <FormField
          v-model="draft.type"
          label="Тип"
          :options="TYPES"
          :errors="fields.type"
          required
        />
        <FormField v-model="draft.amount" label="Сумма, ₽" :errors="fields.amount" required />
        <FormField
          v-model="draft.description"
          class="full-width"
          label="Описание"
          type="textarea"
          :errors="fields.description"
        />
      </div>
    </template>
  </CrudPage>
</template>
