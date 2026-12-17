<template>
  <v-container class="py-4">
    <v-text-field
      v-model="search"
      label="Поиск по номеру или пункту маршрута"
      clearable
    />

    <v-list v-if="filteredRoutes.length" lines="one">
      <v-list-item
        v-for="route in filteredRoutes"
        :key="route.id"
        :to="{ name: 'RouteDetails', params: { id: route.id } }"
        :title="`Маршрут №${route.route_number}`"
        :subtitle="`${route.start_point} — ${route.end_point}, ${route.movement_start}–${route.movement_end}`"
      />
    </v-list>
    <v-alert v-else type="info" variant="tonal">
      Маршруты не найдены.
    </v-alert>
  </v-container>
</template>

<script>
export default {
  name: 'RouteList',
  props: {
    routes: {
      type: Array,
      required: true,
    },
  },
  data() {
    return {
      search: '',
    }
  },
  computed: {
    filteredRoutes() {
      const search = (this.search || '').trim().toLocaleLowerCase()
      if (!search) return this.routes

      return this.routes.filter((route) => [
        route.route_number,
        route.start_point,
        route.end_point,
      ].some((value) => (value || '').toLocaleLowerCase().includes(search)))
    },
  },
}
</script>
