<template>
  <div>
    <v-table v-if="items.length">
      <thead>
        <tr>
          <th>Уровень</th>
          <th>Приоритет</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in items" :key="item.id">
          <td>{{ item.level }}</td>
          <td>{{ item.priority }}</td>
          <td>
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
  name: 'EducationList',
  props: {
    items: {
      type: Array,
      required: true
    }
  },
  emits: ['edit', 'remove']
}
</script>
