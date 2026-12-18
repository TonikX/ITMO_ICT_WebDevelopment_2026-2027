<template>
  <div>
    <div class="d-flex align-center mb-4">
      <h1 class="text-h5">Прайс-лист услуг</h1>
      <v-spacer />
      <v-btn to="/directories" variant="tonal">Редактировать справочники</v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-row dense class="mb-3">
      <v-col cols="12" md="3">
        <v-text-field v-model="filters.code" label="Код услуги" clearable density="compact" />
      </v-col>
      <v-col cols="12" md="3">
        <v-text-field v-model="filters.name" label="Название" clearable density="compact" />
      </v-col>
      <v-col cols="12" md="3">
        <v-select
          v-model="filters.type"
          :items="serviceTypes"
          item-title="name"
          item-value="id"
          label="Вид услуги"
          clearable
          density="compact"
        />
      </v-col>
      <v-col cols="12" md="3" class="d-flex align-center">
        <v-checkbox v-model="filters.activeOnly" label="Только активные" hide-details />
      </v-col>
    </v-row>

    <v-table>
      <thead>
        <tr>
          <th>Код</th>
          <th>Название</th>
          <th>Вид услуги</th>
          <th>Ед. изм.</th>
          <th class="text-right">Цена, ₽</th>
          <th>Активна</th>
          <th />
        </tr>
      </thead>
      <tbody>
        <tr v-for="service in filtered" :key="service.id">
          <td>{{ service.code }}</td>
          <td>{{ service.name }}</td>
          <td>{{ service.service_type_name }}</td>
          <td>{{ service.unit_short_name }}</td>
          <td class="text-right">{{ money(service.price) }}</td>
          <td>{{ service.is_active ? 'Да' : 'Нет' }}</td>
          <td class="text-right">
            <v-btn size="small" variant="text" :to="`/services/${service.id}`">
              Подробнее
            </v-btn>
          </td>
        </tr>
        <tr v-if="!filtered.length">
          <td colspan="7" class="text-center text-medium-emphasis py-4">Ничего не найдено</td>
        </tr>
      </tbody>
    </v-table>
  </div>
</template>

<script>
import { getAll } from '@/api'
import { errorText, money } from '@/format'

export default {
  name: 'ServiceListView',
  data() {
    return {
      services: [],
      serviceTypes: [],
      filters: { code: '', name: '', type: null, activeOnly: false },
      error: '',
    }
  },
  computed: {
    filtered() {
      const code = this.filters.code.trim().toLowerCase()
      const name = this.filters.name.trim().toLowerCase()
      return this.services.filter((service) => {
        if (code && !service.code.toLowerCase().includes(code)) return false
        if (name && !service.name.toLowerCase().includes(name)) return false
        if (this.filters.type && service.service_type !== this.filters.type) return false
        if (this.filters.activeOnly && !service.is_active) return false
        return true
      })
    },
  },
  async mounted() {
    try {
      const [services, serviceTypes] = await Promise.all([
        getAll('/api/services/'),
        getAll('/api/service-types/'),
      ])
      this.services = services
      this.serviceTypes = serviceTypes
    } catch (error) {
      this.error = errorText(error)
    }
  },
  methods: { money },
}
</script>
