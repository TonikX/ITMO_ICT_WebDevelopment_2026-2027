<template>
  <v-container class="py-8">
    <v-btn :to="{ name: 'Buses' }" variant="text" class="mb-4">
      К списку автобусов
    </v-btn>
    <h1 class="text-h4 mb-4">Информация об автобусе</h1>

    <v-alert v-if="errorMessage" type="error" class="mb-4">
      {{ errorMessage }}
    </v-alert>
    <v-progress-linear v-if="loading" indeterminate></v-progress-linear>

    <div v-else-if="bus">
      <v-card class="mb-6">
        <v-card-text>
          <div>ID автобуса: {{ bus.id }}</div>
          <div>Регистрационный номер: {{ bus.registration_number }}</div>
          <div>Тип автобуса: {{ bus.type_name }}</div>
          <div>Вместимость: {{ bus.capacity }}</div>
        </v-card-text>
      </v-card>

      <BusForm :bus="bus" @saved="handleBusSaved" />
      <v-btn
          color="error"
          variant="outlined"
          class="ml-2"
          :loading="deleting"
          @click="deleteBus"
        >
          Удалить автобус
        </v-btn>
    </div>
  </v-container>
</template>

<script>
import api from '@/api'
import BusForm from '@/components/BusForm.vue'

export default {
  name: 'BusDetails',
  components: { BusForm: BusForm },
  props: {
    id: {
      type: String,
      required: true,
    },
  },
  data() {
    return {
      bus: null,
      loading: true,
      deleting: false,
      errorMessage: '',
    }
  },
  watch: {
    id() {
      this.loadBus()
    },
  },
  methods: {
    async loadBus() {
      this.loading = true
      this.errorMessage = ''
      try {
        const response = await api.get(`/api/buses/${this.id}/`)
        this.bus = response.data
        await this.fetchBusTypeById()
      } catch (error) {
        this.errorMessage = this.formatError(error, 'Не удалось загрузить данные автобуса.')
      } finally {
        this.loading = false
      }
    },
    handleBusSaved(bus) {
      this.bus = bus
    },
    formatError(error, fallback) {
      const data = error.response?.data
      if (!data) return fallback
      if (typeof data === 'string') return data
      return Object.entries(data)
        .map(([field, messages]) => `${field}: ${Array.isArray(messages) ? messages.join(', ') : messages}`)
        .join('; ')
    },
    async deleteBus() {
      const fullName = `${this.bus.registration_number}`.trim()
      if (!window.confirm(`Удалить автобус ${fullName}?`)) return

      this.deleting = true
      this.errorMessage = ''
      try {
        await api.delete(`/api/buses/${this.id}/delete/`)
        this.$router.replace({ name: 'Buses' })
      } catch (error) {
        this.errorMessage = this.formatError(error, 'Не удалось удалить автобус.')
      } finally {
        this.deleting = false
      }
    },
    async fetchBusTypeById() {
      try {
        const response = await api.get(`/api/bus-types/${this.bus.bus_type}/`)
        this.bus.type_name = response.data.type_name
        this.bus.capacity = response.data.capacity
        return response.data
      } catch (error) {
        console.error('Ошибка при получении типа автобуса:', error)
        return null
      }
    }
  },
  mounted() {
    this.loadBus()
  },
}
</script>
