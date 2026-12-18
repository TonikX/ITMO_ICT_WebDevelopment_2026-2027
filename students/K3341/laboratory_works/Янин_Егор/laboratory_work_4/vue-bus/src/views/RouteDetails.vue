<template>
  <v-container class="py-8">
    <v-btn :to="{ name: 'Routes' }" variant="text" class="mb-4">
      К списку маршрутов
    </v-btn>
    <h1 class="text-h4 mb-4">Информация о маршруте</h1>

    <v-alert v-if="errorMessage" type="error" class="mb-4">
      {{ errorMessage }}
    </v-alert>
    <v-progress-linear v-if="loading" indeterminate />

    <div v-else-if="route">
      <v-card class="mb-6">
        <v-card-text>
          <div>ID маршрута: {{ route.id }}</div>
          <div>Номер маршрута: {{ route.route_number }}</div>
          <div>Начальный пункт: {{ route.start_point }}</div>
          <div>Конечный пункт: {{ route.end_point }}</div>
          <div>Движение: {{ route.movement_start }}–{{ route.movement_end }}</div>
          <div>Интервал движения: {{ route.interval_minutes }} мин.</div>
          <div>Продолжительность: {{ route.duration_minutes }} мин.</div>
        </v-card-text>
      </v-card>

      <RouteForm :route="route" @saved="handleRouteSaved" />
      <v-btn
        color="error"
        variant="outlined"
        class="ml-2"
        :loading="deleting"
        @click="deleteRoute"
      >
        Удалить маршрут
      </v-btn>
    </div>
  </v-container>
</template>

<script>
import api from '@/api'
import RouteForm from '@/components/RouteForm.vue'

export default {
  name: 'RouteDetails',
  components: { RouteForm },
  props: {
    id: {
      type: String,
      required: true,
    },
  },
  data() {
    return {
      route: null,
      loading: true,
      deleting: false,
      errorMessage: '',
    }
  },
  watch: {
    id() {
      this.loadRoute()
    },
  },
  methods: {
    async loadRoute() {
      this.loading = true
      this.errorMessage = ''
      try {
        const response = await api.get(`/api/routes/${this.id}/`)
        this.route = response.data
      } catch (error) {
        this.errorMessage = this.formatError(error, 'Не удалось загрузить данные маршрута.')
      } finally {
        this.loading = false
      }
    },
    handleRouteSaved(route) {
      this.route = route
    },
    formatError(error, fallback) {
      const data = error.response?.data
      if (!data) return fallback
      if (typeof data === 'string') return data
      return Object.entries(data)
        .map(([field, messages]) => `${field}: ${Array.isArray(messages) ? messages.join(', ') : messages}`)
        .join('; ')
    },
    async deleteRoute() {
      if (!window.confirm(`Удалить маршрут №${this.route.route_number}?`)) return

      this.deleting = true
      this.errorMessage = ''
      try {
        await api.delete(`/api/routes/delete/${this.id}/`)
        this.$router.replace({ name: 'Routes' })
      } catch (error) {
        this.errorMessage = this.formatError(error, 'Не удалось удалить маршрут.')
      } finally {
        this.deleting = false
      }
    },
  },
  mounted() {
    this.loadRoute()
  },
}
</script>
