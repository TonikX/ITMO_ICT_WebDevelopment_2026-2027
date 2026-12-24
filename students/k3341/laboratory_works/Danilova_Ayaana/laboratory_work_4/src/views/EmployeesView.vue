<script setup lang="ts">
import { employees } from '@/api/resources'
import CrudPage from '@/components/CrudPage.vue'
import FormField from '@/components/FormField.vue'
import { choices, EMPLOYEE_ROLES, personName } from '@/presentation'
import type { Employee } from '@/types/api'
import type { Column } from '@/types/ui'

type Draft = Omit<Employee, 'id' | 'role'> & { role: string }
const ROLES = choices(EMPLOYEE_ROLES)
const COLUMNS: Column<Employee>[] = [
  { title: 'Фамилия и имя', value: personName },
  { title: 'Роль', value: (row) => EMPLOYEE_ROLES[row.role] },
  { title: 'Электронная почта', value: (row) => row.email },
]
const FILTERS = [{ key: 'role', label: 'Роль', options: ROLES }]

function toDraft(row?: Employee): Draft {
  return {
    first_name: row?.first_name ?? '',
    last_name: row?.last_name ?? '',
    email: row?.email ?? '',
    role: row?.role ?? '',
  }
}
function toPayload(draft: Draft): Omit<Employee, 'id'> {
  return { ...draft, role: draft.role as Employee['role'] }
}
</script>

<template>
  <CrudPage
    title="Сотрудники"
    singular="сотрудника"
    :resource="employees"
    :columns="COLUMNS"
    :filters="FILTERS"
    :record-name="personName"
    :to-draft="toDraft"
    :to-payload="toPayload"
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
        <FormField
          v-model="draft.role"
          label="Роль"
          :options="ROLES"
          :errors="fields.role"
          required
        />
      </div>
    </template>
  </CrudPage>
</template>
