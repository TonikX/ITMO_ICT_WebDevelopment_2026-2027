<template>
  <v-table density="comfortable">
    <thead>
      <tr><th>Читатель</th><th>Билет</th><th>Телефон</th><th>Книги</th></tr>
    </thead>
    <tbody>
      <tr v-for="r in readers" :key="r.id">
        <td><router-link :to="`/readers/${r.id}`">{{ r.full_name }}</router-link></td>
        <td>{{ r.ticket_number }}</td>
        <td class="nowrap">{{ r.phone }}</td>
        <td>
          <div v-for="loan in r.loans" :key="loan.id" class="py-1">
            {{ loan.book.title }}
            <span class="text-medium-emphasis">— {{ loan.inventory_number }}, выдана {{ formatDate(loan.loan_date) }}</span>
          </div>
        </td>
      </tr>
      <tr v-if="!readers.length"><td colspan="4" class="text-medium-emphasis">Таких читателей нет</td></tr>
    </tbody>
  </v-table>
</template>

<script setup>
import { formatDate } from '@/utils/format'

defineProps({ readers: { type: Array, required: true } })
</script>
