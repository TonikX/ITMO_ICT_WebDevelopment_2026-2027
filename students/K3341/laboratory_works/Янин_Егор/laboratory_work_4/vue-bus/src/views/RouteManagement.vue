<template>
  <v-container class="py-8">
    <h1 class="text-h4 mb-4">Управление маршрутами</h1>

    <v-alert v-if="errorMessage" type="error" class="mb-4">
      {{ errorMessage }}
    </v-alert>
    <v-progress-linear v-if="loading" indeterminate class="mb-4" />

    <h2 class="text-h5 mb-2">Добавить маршрут</h2>
    <RouteForm @saved="handleRouteSaved" />

    <v-divider class="my-4" />
    <h2 class="text-h5">Список маршрутов</h2>
    <RouteList :routes="routes" />
  </v-container>
</template>

<script>
import api from '@/api'
import RouteForm from '@/components/RouteForm.vue'
import RouteList from '@/components/RouteList.vue'

export default {
  name: 'RouteManagement',
  components: { RouteForm, RouteList },
  data() {
    return {
      routes: [],
      loading: true,
      errorMessage: '',
    }
  },
  methods: {
    async fetchRoutes() {
      this.loading = true
      this.errorMessage = ''
      try {
        const response = await api.get('/api/routes/')
        if (!Array.isArray(response.data)) {
          throw new Error('Сервер вернул данные в неожиданном формате.')
        }
        this.routes = response.data
      } catch (error) {
        this.errorMessage =
          error.response?.data?.detail ||
          error.message ||
          'Не удалось загрузить список маршрутов.'
      } finally {
        this.loading = false
      }
    },
    handleRouteSaved() {
      this.fetchRoutes()
    },
  },
  mounted() {
    this.fetchRoutes()
  },
}
</script>
