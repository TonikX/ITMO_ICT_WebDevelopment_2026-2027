<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { books, customers, orders } from '@/api/resources'
import CrudPage from '@/components/CrudPage.vue'
import FormField from '@/components/FormField.vue'
import { useRequest } from '@/composables/useRequest'
import { choices, date, optionLabel, ORDER_STATUSES } from '@/presentation'
import type { ApiError, Book, Customer, Order, OrderItem } from '@/types/api'
import type { Column } from '@/types/ui'

type ItemDraft = Omit<OrderItem, 'quantity'> & { key: number; quantity: string }
type Draft = Omit<Order, 'id' | 'status' | 'items'> & { status: string; items: ItemDraft[] }
let nextKey = 0

const STATUSES = choices(ORDER_STATUSES)
const options = useRequest<[Customer[], Book[]]>()
const { loading, error } = options
const customerOptions = computed(() =>
  (options.data.value?.[0] ?? []).map((row) => ({ title: row.name, value: row.id })),
)
const bookOptions = computed(() =>
  (options.data.value?.[1] ?? []).map((row) => ({ title: row.title, value: row.id })),
)
const filters = computed(() => [
  { key: 'customer', label: 'Заказчик', options: customerOptions.value },
  { key: 'status', label: 'Статус', options: STATUSES },
  { key: 'ordered_on__gte', label: 'Дата заказа с', type: 'date' },
  { key: 'ordered_on__lte', label: 'Дата заказа по', type: 'date' },
])
const COLUMNS: Column<Order>[] = [
  { title: 'Номер', value: (row) => row.number },
  { title: 'Заказчик', value: (row) => optionLabel(customerOptions.value, row.customer) },
  { title: 'Дата заказа', value: (row) => date(row.ordered_on) },
  { title: 'Статус', value: (row) => ORDER_STATUSES[row.status] },
  { title: 'Позиций', value: (row) => row.items.length },
]
function loadOptions(): Promise<void> {
  return options.run(() => Promise.all([customers.list(), books.list()]))
}
function itemDraft(row?: OrderItem): ItemDraft {
  return {
    key: ++nextKey,
    book: row?.book ?? '',
    quantity: row ? String(row.quantity) : '1',
    purchase_price: row?.purchase_price ?? '',
  }
}
function toDraft(row?: Order): Draft {
  return {
    number: row?.number ?? '',
    customer: row?.customer ?? '',
    ordered_on: row?.ordered_on ?? '',
    status: row?.status ?? 'new',
    items: row?.items.map(itemDraft) ?? [itemDraft()],
  }
}
function validateDraft(draft: Draft): ApiError | null {
  return draft.items.length
    ? null
    : { message: '', fields: { items: ['Добавьте хотя бы одну позицию.'] } }
}
function toPayload(draft: Draft): Omit<Order, 'id'> {
  return {
    number: draft.number,
    customer: draft.customer,
    ordered_on: draft.ordered_on,
    status: draft.status as Order['status'],
    items: draft.items.map((row) => ({
      book: row.book,
      quantity: Number(row.quantity),
      purchase_price: row.purchase_price,
    })),
  }
}
onMounted(loadOptions)
</script>

<template>
  <CrudPage
    title="Заказы"
    singular="заказ"
    :resource="orders"
    :columns="COLUMNS"
    :filters="filters"
    :record-name="(row) => row.number"
    :to-draft="toDraft"
    :to-payload="toPayload"
    :validate-draft="validateDraft"
    :options-loading="loading"
    :options-error="error"
    :retry-options="loadOptions"
  >
    <template #form="{ draft, fields }">
      <div class="form-grid">
        <FormField v-model="draft.number" label="Номер" :errors="fields.number" required />
        <FormField
          v-model="draft.customer"
          label="Заказчик"
          :options="customerOptions"
          :errors="fields.customer"
          required
        />
        <FormField
          v-model="draft.ordered_on"
          label="Дата заказа"
          type="date"
          :errors="fields.ordered_on"
          required
        />
        <FormField
          v-model="draft.status"
          label="Статус"
          :options="STATUSES"
          :errors="fields.status"
          required
        />
      </div>
      <section class="nested-section">
        <h2>Позиции заказа</h2>
        <p
          v-for="message in [...(fields.items ?? []), ...(fields['items.non_field_errors'] ?? [])]"
          :key="message"
          class="field-error"
          role="alert"
        >
          {{ message }}
        </p>
        <fieldset v-for="(row, index) in draft.items" :key="row.key" class="nested-row">
          <legend>Позиция {{ index + 1 }}</legend>
          <div class="form-grid">
            <FormField
              v-model="row.book"
              label="Книга"
              :options="bookOptions"
              :errors="fields['items.' + index + '.book']"
              required
            />
            <FormField
              v-model="row.quantity"
              label="Количество"
              type="number"
              :errors="fields['items.' + index + '.quantity']"
              required
            />
            <FormField
              v-model="row.purchase_price"
              label="Цена покупки, ₽"
              :errors="fields['items.' + index + '.purchase_price']"
              required
            />
          </div>
          <v-btn variant="text" size="small" color="error" @click="draft.items.splice(index, 1)"
            >Убрать позицию</v-btn
          >
        </fieldset>
        <v-btn variant="tonal" color="primary" @click="draft.items.push(itemDraft())"
          >Добавить позицию</v-btn
        >
      </section>
    </template>
  </CrudPage>
</template>
