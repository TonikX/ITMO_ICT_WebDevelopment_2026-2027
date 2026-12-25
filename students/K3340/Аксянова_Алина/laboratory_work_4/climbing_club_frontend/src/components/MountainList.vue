<template>
  <v-card class="mb-6">
    <v-card-title>Список гор</v-card-title>

    <v-table>
      <thead>
        <tr>
          <th>Название</th>
          <th>Страна</th>
          <th>Регион</th>
          <th>Высота, м</th>
          <th>Действия</th>
        </tr>
      </thead>

      <tbody>
        <tr v-for="mountain in mountains" :key="mountain.id">
          <td>{{ mountain.name }}</td>
          <td>{{ mountain.country }}</td>
          <td>{{ mountain.region }}</td>
          <td>{{ mountain.height_m }}</td>

          <td>
            <v-btn
              icon="mdi-pencil"
              color="primary"
              variant="text"
              size="small"
              title="Редактировать"
              @click="$emit('edit', mountain)"
            />

            <v-btn
              icon="mdi-delete"
              color="error"
              variant="text"
              size="small"
              title="Удалить"
              @click="$emit('delete', mountain)"
            />
          </td>
        </tr>
      </tbody>
    </v-table>
  </v-card>
</template>

<script>
export default {
  name: 'MountainList',

  props: {
    mountains: Array
  },

  emits: ['edit', 'delete']
}
</script>