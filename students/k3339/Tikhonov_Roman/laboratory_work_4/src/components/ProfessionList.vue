<template>
  <div>
    <v-table v-if="items.length">
      <thead>
        <tr>
          <th>Название</th>
          <th>Описание</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in items" :key="item.id">
          <td>{{ item.name }}</td>
          <td>{{ item.description }}</td>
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
  name: 'ProfessionList',
  props: {
    items: {
      type: Array,
      required: true
    }
  },
  emits: ['edit', 'remove']
}
</script>
