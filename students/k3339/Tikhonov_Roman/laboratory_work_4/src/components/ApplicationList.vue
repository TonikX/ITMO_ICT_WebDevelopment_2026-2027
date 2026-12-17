<template>
  <div>
    <v-table v-if="items.length">
      <thead>
        <tr>
          <th>Соискатель</th>
          <th>Вакансия</th>
          <th>Дата предложения</th>
          <th>Статус</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in items" :key="item.id">
          <td>{{ fullNameOf(applicantById(item.applicant)) }}</td>
          <td>{{ vacancyTitle(item.vacancy) }}</td>
          <td>{{ item.offer_date }}</td>
          <td>
            <v-chip :color="statusColor(item.status)" size="small">{{ statusText(item.status) }}</v-chip>
          </td>
          <td>
            <template v-if="item.status === 'pending'">
              <v-btn variant="text" color="success" @click="$emit('accept', item)">Принять</v-btn>
              <v-btn variant="text" color="warning" @click="$emit('reject', item)">Отклонить</v-btn>
            </template>
            <v-btn variant="text" color="primary" @click="$emit('edit', item)">Изменить</v-btn>
            <v-btn variant="text" color="error" @click="$emit('remove', item)">Удалить</v-btn>
          </td>
        </tr>
      </tbody>
    </v-table>
    <p v-else class="mt-2">Нет заявок по заданным фильтрам</p>
  </div>
</template>

<script>
import { nameById, fullNameOf, vacancyTitleOf } from '@/utils/lookup'

export default {
  name: 'ApplicationList',
  props: {
    items: {
      type: Array,
      required: true
    },
    applicants: {
      type: Array,
      required: true
    },
    vacancies: {
      type: Array,
      required: true
    },
    professions: {
      type: Array,
      required: true
    },
    employers: {
      type: Array,
      required: true
    }
  },
  emits: ['accept', 'reject', 'edit', 'remove'],
  methods: {
    nameById,
    fullNameOf,
    applicantById(id) {
      return this.applicants.find((item) => item.id === id) || { last_name: id }
    },
    vacancyTitle(id) {
      const vacancy = this.vacancies.find((item) => item.id === id)
      if (!vacancy) {
        return id
      }
      return vacancyTitleOf(vacancy, this.professions, this.employers)
    },
    statusText(status) {
      const texts = { pending: 'на рассмотрении', accepted: 'принята', rejected: 'отклонена' }
      return texts[status] || status
    },
    statusColor(status) {
      const colors = { pending: 'warning', accepted: 'success', rejected: 'grey' }
      return colors[status] || 'grey'
    }
  }
}
</script>
