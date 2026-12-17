<template>
  <div>
    <v-table v-if="items.length">
      <thead>
        <tr>
          <th>Работодатель</th>
          <th>Профессия</th>
          <th>Образование</th>
          <th>Зарплата</th>
          <th>Стаж</th>
          <th>Статус</th>
          <th>Дней с подачи</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in items" :key="item.id">
          <td>{{ nameById(employers, item.employer) }}</td>
          <td>{{ nameById(professions, item.profession) }}</td>
          <td>{{ nameById(educations, item.education, 'level') }}</td>
          <td>{{ item.salary_min }} - {{ item.salary_max }}</td>
          <td>{{ item.required_experience }}</td>
          <td>
            <v-chip :color="item.status === 'open' ? 'success' : 'grey'" size="small">
              {{ item.status === 'open' ? 'открыта' : 'закрыта' }}
            </v-chip>
          </td>
          <td>{{ daysSince(item) }}</td>
          <td>
            <v-btn variant="text" color="primary" @click="$emit('edit', item)">Изменить</v-btn>
            <v-btn variant="text" color="error" @click="$emit('remove', item)">Удалить</v-btn>
          </td>
        </tr>
      </tbody>
    </v-table>
    <p v-else class="mt-2">Нет вакансий по заданным фильтрам</p>
  </div>
</template>

<script>
import { nameById } from '@/utils/lookup'

export default {
  name: 'VacancyList',
  props: {
    items: {
      type: Array,
      required: true
    },
    employers: {
      type: Array,
      required: true
    },
    professions: {
      type: Array,
      required: true
    },
    educations: {
      type: Array,
      required: true
    }
  },
  emits: ['edit', 'remove'],
  methods: {
    nameById,
    daysSince(item) {
      if (item.status !== 'open') {
        return '-'
      }
      const ms = Date.now() - Date.parse(item.submission_date)
      return Math.floor(ms / 86400000)
    }
  }
}
</script>
