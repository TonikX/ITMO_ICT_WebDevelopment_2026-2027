<template>
  <div>
    <v-table v-if="items.length">
      <thead>
        <tr>
          <th>Соискатель</th>
          <th>Курс</th>
          <th>Дата завершения</th>
          <th>Полученный разряд</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in items" :key="item.id">
          <td>{{ applicantTitle(item.applicant) }}</td>
          <td>{{ nameById(courses, item.course) }}</td>
          <td>{{ item.completion_date || '-' }}</td>
          <td>{{ item.resulting_rank || '-' }}</td>
          <td>
            <v-btn variant="text" color="primary" @click="$emit('edit', item)">Изменить</v-btn>
            <v-btn variant="text" color="error" @click="$emit('remove', item)">Удалить</v-btn>
          </td>
        </tr>
      </tbody>
    </v-table>
    <p v-else class="mt-2">Нет записей на курсы</p>
  </div>
</template>

<script>
import { nameById, fullNameOf } from '@/utils/lookup'

export default {
  name: 'EnrollmentList',
  props: {
    items: {
      type: Array,
      required: true
    },
    courses: {
      type: Array,
      required: true
    },
    applicants: {
      type: Array,
      required: true
    }
  },
  emits: ['edit', 'remove'],
  methods: {
    nameById,
    applicantTitle(id) {
      const applicant = this.applicants.find((item) => item.id === id)
      return applicant ? fullNameOf(applicant) : id
    }
  }
}
</script>
