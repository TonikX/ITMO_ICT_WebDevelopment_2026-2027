<template>
  <div>
    <v-table v-if="items.length">
      <thead>
        <tr>
          <th>Соискатель</th>
          <th>Номер</th>
          <th>Начало</th>
          <th>Окончание</th>
          <th>Сумма</th>
          <th>Статус</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in items" :key="item.id">
          <td>{{ applicantTitle(item.applicant) }}</td>
          <td>{{ item.allowance_no }}</td>
          <td>{{ item.start_date }}</td>
          <td>{{ item.end_date || '-' }}</td>
          <td>{{ item.amount }}</td>
          <td>
            <v-chip :color="item.status === 'active' ? 'success' : 'grey'" size="small">{{ item.status === 'active' ? 'выплачивается' : 'прекращено' }}</v-chip>
          </td>
          <td>
            <v-btn v-if="item.status === 'active'" variant="text" color="warning" @click="$emit('stop', item)">Приостановить</v-btn>
            <v-btn variant="text" color="primary" @click="$emit('edit', item)">Изменить</v-btn>
            <v-btn variant="text" color="error" @click="$emit('remove', item)">Удалить</v-btn>
          </td>
        </tr>
      </tbody>
    </v-table>
    <p v-else class="mt-2">Нет пособий</p>
  </div>
</template>

<script>
import { fullNameOf } from '@/utils/lookup'

export default {
  name: 'AllowanceList',
  props: {
    items: {
      type: Array,
      required: true
    },
    applicants: {
      type: Array,
      required: true
    }
  },
  emits: ['stop', 'edit', 'remove'],
  methods: {
    applicantTitle(id) {
      const applicant = this.applicants.find((item) => item.id === id)
      return applicant ? fullNameOf(applicant) : id
    }
  }
}
</script>
