<script setup lang="ts">
import { customers } from '@/api/resources'
import CrudPage from '@/components/CrudPage.vue'
import FormField from '@/components/FormField.vue'
import type { Customer } from '@/types/api'
import type { Column } from '@/types/ui'

type Draft = Omit<Customer, 'id'>
const COLUMNS: Column<Customer>[] = [
  { title: 'Наименование', value: (row) => row.name },
  { title: 'Электронная почта', value: (row) => row.email },
  { title: 'Телефон', value: (row) => row.phone },
]
const FILTERS = [
  { key: 'name__icontains', label: 'Наименование' },
  { key: 'email', label: 'Электронная почта', type: 'email' },
]
function toDraft(row?: Draft): Draft {
  return { name: row?.name ?? '', email: row?.email ?? '', phone: row?.phone ?? '' }
}
</script>

<template>
  <CrudPage
    title="Заказчики"
    singular="заказчика"
    :resource="customers"
    :columns="COLUMNS"
    :filters="FILTERS"
    :record-name="(row) => row.name"
    :to-draft="toDraft"
    :to-payload="toDraft"
  >
    <template #form="{ draft, fields }">
      <div class="form-grid">
        <FormField v-model="draft.name" label="Наименование" :errors="fields.name" required />
        <FormField
          v-model="draft.email"
          label="Электронная почта"
          type="email"
          :errors="fields.email"
          required
        />
        <FormField
          v-model="draft.phone"
          label="Телефон"
          type="tel"
          :errors="fields.phone"
          required
        />
      </div>
    </template>
  </CrudPage>
</template>
