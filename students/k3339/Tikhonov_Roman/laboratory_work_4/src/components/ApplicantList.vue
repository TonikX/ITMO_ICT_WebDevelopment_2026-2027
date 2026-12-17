<template>
  <div>
    <v-table v-if="items.length">
      <thead>
        <tr>
          <th>ФИО</th>
          <th>Паспорт</th>
          <th>Дата рождения</th>
          <th>Адрес</th>
          <th>Телефон</th>
          <th>Профессия</th>
          <th>Образование</th>
          <th>Стаж</th>
          <th>Разряд</th>
          <th>Последняя зарплата</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in items" :key="item.id">
          <td>{{ fullName(item) }}</td>
          <td>{{ item.passport_number }}</td>
          <td>{{ item.date_of_birth }}</td>
          <td>{{ item.address }}</td>
          <td>{{ item.phone }}</td>
          <td>{{ nameById(professions, item.profession) }}</td>
          <td>{{ nameById(educations, item.education, 'level') }}</td>
          <td>{{ item.experience_years }}</td>
          <td>{{ item.rank }}</td>
          <td>{{ item.last_salary }}</td>
          <td>
            <v-btn variant="text" color="primary" @click="$emit('open', item)">Карточка</v-btn>
            <v-btn variant="text" color="primary" @click="$emit('edit', item)">Изменить</v-btn>
            <v-btn variant="text" color="error" @click="$emit('remove', item)">Удалить</v-btn>
          </td>
        </tr>
      </tbody>
    </v-table>
    <p v-else class="mt-2">Нет соискателей по заданным условиям поиска</p>
  </div>
</template>

<script>
import { nameById, fullNameOf } from '@/utils/lookup'

export default {
  name: 'ApplicantList',
  props: {
    items: {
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
  emits: ['open', 'edit', 'remove'],
  methods: {
    nameById,
    fullName: fullNameOf
  }
}
</script>
