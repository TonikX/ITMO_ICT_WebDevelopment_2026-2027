<script setup>
import { ref } from 'vue'
import RegistryTable from '../components/RegistryTable.vue'
import { organizationFields, personFields } from '../fields'

const tab = ref('organizations')
const organizationHeaders = [
  { title: 'Код', key: 'code' },
  { title: 'Наименование', key: 'full_name' },
  { title: 'Адрес', key: 'address' },
]
const personHeaders = [
  { title: 'Фамилия', key: 'last_name' },
  { title: 'Имя', key: 'first_name' },
  { title: 'Отчество', key: 'middle_name' },
  { title: 'Дата рождения', key: 'birth_date' },
]
</script>

<template>
  <div class="page-heading">
    <h1>
      Клиенты
    </h1>
  </div>
  <v-tabs v-model="tab" color="primary" class="mb-5">
    <v-tab value="organizations">
      Организации
    </v-tab>
    <v-tab value="individuals">
      Физические лица
    </v-tab>
  </v-tabs>
  <RegistryTable
    v-if="tab === 'organizations'"
    resource="organizations"
    title="организация"
    :headers="organizationHeaders"
    :fields="organizationFields"
    detail-path="/organizations"
  />
  <RegistryTable
    v-else
    resource="individuals"
    title="физическое лицо"
    :headers="personHeaders"
    :fields="personFields"
    detail-path="/individuals"
  />
</template>
