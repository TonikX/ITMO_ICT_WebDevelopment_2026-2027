<template>
  <v-container class="py-8">
    <v-btn :to="{ name: 'DriverManagment' }" variant="text" class="mb-4">
      К списку водителей
    </v-btn>
    <h1 class="text-h4 mb-4">Информация о водителе</h1>

    <v-alert v-if="errorMessage" type="error" class="mb-4">
      {{ errorMessage }}
    </v-alert>
    <v-progress-linear v-if="loading" indeterminate></v-progress-linear>

    <div v-else-if="driver">
      <v-card class="mb-6">
        <v-card-text>
          <div>ID водителя: {{ driver.id }}</div>
          <div>ID учетной записи: {{ driver.user }}</div>
          <div>
            Маршруты:
            {{ driver.routes.length ? driver.routes.join(', ') : 'Не назначены' }}
          </div>
        </v-card-text>
      </v-card>

      <DriverForm :driver="driver" @saved="handleDriverSaved" />
      <v-btn
          color="error"
          variant="outlined"
          class="ml-2"
          :loading="deleting"
          @click="deleteDriver"
        >
          Удалить водителя
        </v-btn>
    </div>
  </v-container>
</template>

<script>
import api from '@/api'
import DriverForm from '@/components/DriverForm.vue'

export default {
  name: 'DriverDetails',
  components: { DriverForm },
  props: {
    id: {
      type: String,
      required: true,
    },
  },
  data() {
    return {
      driver: null,
      loading: true,
      deleting: false,
      errorMessage: '',
    }
  },
  watch: {
    id() {
      this.loadDriver()
    },
  },
  methods: {
    async loadDriver() {
      this.loading = true
      this.errorMessage = ''
      try {
        const response = await api.get(`/api/drivers/${this.id}/`)
        this.driver = response.data
      } catch (error) {
        this.errorMessage = this.formatError(error, 'Не удалось загрузить данные водителя.')
      } finally {
        this.loading = false
      }
    },
    handleDriverSaved(driver) {
      this.driver = driver
    },
    formatError(error, fallback) {
      const data = error.response?.data
      if (!data) return fallback
      if (typeof data === 'string') return data
      return Object.entries(data)
        .map(([field, messages]) => `${field}: ${Array.isArray(messages) ? messages.join(', ') : messages}`)
        .join('; ')
    },
    async deleteDriver() {
      const fullName = `${this.driver.surname} ${this.driver.name}`.trim()
      if (!window.confirm(`Удалить водителя ${fullName}?`)) return

      this.deleting = true
      this.errorMessage = ''
      try {
        await api.delete(`/api/drivers/${this.id}/delete/`)
        this.$router.replace({ name: 'DriverManagment' })
      } catch (error) {
        this.errorMessage = this.formatError(error, 'Не удалось удалить водителя.')
      } finally {
        this.deleting = false
      }
    },
  },
  mounted() {
    this.loadDriver()
  },
}
</script>
