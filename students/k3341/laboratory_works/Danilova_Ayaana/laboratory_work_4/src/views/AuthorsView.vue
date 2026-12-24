<script setup lang="ts">
import { authors } from '@/api/resources'
import CrudPage from '@/components/CrudPage.vue'
import FormField from '@/components/FormField.vue'
import { personName } from '@/presentation'
import type { Author } from '@/types/api'
import type { Column } from '@/types/ui'

type Draft = Omit<Author, 'id'>
const COLUMNS: Column<Author>[] = [
  { title: 'Фамилия', value: (row) => row.last_name },
  { title: 'Имя', value: (row) => row.first_name },
  { title: 'Электронная почта', value: (row) => row.email },
]
const FILTERS = [
  { key: 'last_name', label: 'Фамилия' },
  { key: 'email', label: 'Электронная почта', type: 'email' },
]
function toDraft(row?: Draft): Draft {
  return {
    first_name: row?.first_name ?? '',
    last_name: row?.last_name ?? '',
    email: row?.email ?? '',
  }
}
</script>

<template>
  <CrudPage
    title="Авторы"
    singular="автора"
    :resource="authors"
    :columns="COLUMNS"
    :filters="FILTERS"
    :record-name="personName"
    :to-draft="toDraft"
    :to-payload="toDraft"
  >
    <template #form="{ draft, fields }">
      <div class="form-grid">
        <FormField v-model="draft.last_name" label="Фамилия" :errors="fields.last_name" required />
        <FormField v-model="draft.first_name" label="Имя" :errors="fields.first_name" required />
        <FormField
          v-model="draft.email"
          label="Электронная почта"
          type="email"
          :errors="fields.email"
          required
        />
      </div>
    </template>
  </CrudPage>
</template>
