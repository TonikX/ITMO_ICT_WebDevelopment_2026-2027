<script setup>
import RegistryTable from '../components/RegistryTable.vue'
import { agentFields } from '../fields'

const headers = [
  { title: 'Фамилия', key: 'last_name' },
  { title: 'Имя', key: 'first_name' },
  { title: 'Отчество', key: 'middle_name' },
  { title: 'Телефон', key: 'phone' },
  { title: 'Почта', key: 'email' },
]
</script>

<template>
  <div class="page-heading">
    <h1>
      Страховые агенты
    </h1>
  </div>
  <RegistryTable
    resource="agents"
    title="агент"
    :headers="headers"
    :fields="agentFields"
    detail-path="/agents"
  />
</template>
