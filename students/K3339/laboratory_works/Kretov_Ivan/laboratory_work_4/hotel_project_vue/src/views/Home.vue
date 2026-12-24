<template>
  <v-alert v-if="error" type="error">{{ error }}</v-alert>
  <v-card class="hotel-banner pa-7 mb-6">
    <h1>Гостиница "Нева"</h1>
    <p v-if="info" class="mb-6">На {{ info.date }} свободно {{ info.free_rooms }} из {{ total }} номеров</p>
    <v-btn to="/rooms" color="surface">Посмотреть номера →</v-btn>
  </v-card>
  <v-row>
    <v-col v-for="section in sections" :key="section.path" cols="12" sm="4">
      <v-card :to="section.path" height="100%" class="pa-6">
        <h2 class="text-primary">{{ section.title }} →</h2>
        <p>{{ section.description }}</p>
      </v-card>
    </v-col>
  </v-row>
</template>

<script>
import api, { errorText } from '@/api'

export default {
  data() {
    return {
      info: null, total: 0, error: '',
      sections: [
        { path: '/stays', title: 'Заселение', description: 'Проверить даты, оформить заезд или выезд' },
        { path: '/guests', title: 'Гости', description: 'Добавить гостя или найти его по номеру и датам' },
        { path: '/reports', title: 'Отчёты', description: 'Посмотреть загрузку номеров и доход за квартал' }
      ]
    }
  },
  async mounted() {
    try {
      this.total = (await api.get('rooms/')).data.length
      this.info = (await api.get('rooms/free/')).data
    } catch (e) {
      this.error = errorText(e)
    }
  }
}
</script>
