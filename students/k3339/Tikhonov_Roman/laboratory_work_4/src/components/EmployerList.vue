<template>
  <div>
    <v-table v-if="items.length">
      <thead>
        <tr>
          <th>Название</th>
          <th>Адрес</th>
          <th>Контактное лицо</th>
          <th>Телефон</th>
          <th>Email</th>
          <th>ИНН</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in items" :key="item.id">
          <td>{{ item.name }}</td>
          <td>{{ item.address }}</td>
          <td>{{ item.contact_person }}</td>
          <td>{{ item.phone }}</td>
          <td>{{ item.email }}</td>
          <td>{{ item.inn }}</td>
          <td>
            <v-btn variant="text" color="primary" @click="$emit('open', item)">Вакансии</v-btn>
            <v-btn variant="text" color="primary" @click="$emit('edit', item)">Изменить</v-btn>
            <v-btn variant="text" color="error" @click="$emit('remove', item)">Удалить</v-btn>
          </td>
        </tr>
      </tbody>
    </v-table>
    <p v-else class="mt-2">Нет записей</p>
  </div>
</template>

<script>
export default {
  name: 'EmployerList',
  props: {
    items: {
      type: Array,
      required: true
    }
  },
  emits: ['open', 'edit', 'remove']
}
</script>
