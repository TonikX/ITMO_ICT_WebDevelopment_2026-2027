<template>
  <div>
    <v-btn variant="text" to="/services" class="mb-2">← К прайс-листу</v-btn>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-card v-if="service" class="pa-4">
      <v-card-title>{{ service.code }} — {{ service.name }}</v-card-title>
      <v-card-text>
        <v-row>
          <v-col cols="12" sm="6" md="3">
            <div class="text-caption">Вид услуги</div>
            <div>{{ service.service_type_name }}</div>
          </v-col>
          <v-col cols="12" sm="6" md="3">
            <div class="text-caption">Единица измерения</div>
            <div>{{ service.unit_short_name }}</div>
          </v-col>
          <v-col cols="12" sm="6" md="3">
            <div class="text-caption">Цена</div>
            <div>{{ money(service.price) }} ₽</div>
          </v-col>
          <v-col cols="12" sm="6" md="3">
            <div class="text-caption">Активна</div>
            <div>{{ service.is_active ? 'Да' : 'Нет' }}</div>
          </v-col>
        </v-row>

        <h2 class="text-subtitle-1 mt-4 mb-2">Материалы для выполнения услуги</h2>
        <div v-if="service.materials?.length">
          <v-chip v-for="material in service.materials" :key="material.id" class="mr-2 mb-2">
            {{ material.name }}
          </v-chip>
        </div>
        <div v-else class="text-medium-emphasis">Материалы не указаны</div>
      </v-card-text>
    </v-card>
  </div>
</template>

<script>
import api from '@/api'
import { errorText, money } from '@/format'

export default {
  name: 'ServiceDetailView',
  data() {
    return { service: null, error: '' }
  },
  async mounted() {
    try {
      const { data } = await api.get(`/api/services/${this.$route.params.id}/`)
      this.service = data
    } catch (error) {
      this.error = errorText(error)
    }
  },
  methods: { money },
}
</script>
