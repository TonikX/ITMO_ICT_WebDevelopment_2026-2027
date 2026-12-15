<template>
  <v-container class="py-8" max-width="900">
    <h1 class="text-h4 mb-6">Портал информации о воинах в онлайн-РПГ</h1>

    <v-btn color="primary" class="mb-4" :loading="loading" @click="fetchWarriors">
      Получить список воинов
    </v-btn>

    <v-alert v-if="error" type="error" class="mb-4" role="alert">{{ error }}</v-alert>

    <warrior-form class="mb-6" @created="fetchWarriors" />
    <warrior-list :warriors="warriors" />
  </v-container>
</template>

<script>
import { api } from '@/api'
import WarriorForm from '@/components/WarriorForm.vue'
import WarriorList from '@/components/WarriorList.vue'

export default {
  name: 'Warriors',
  components: { WarriorForm, WarriorList },
  data() {
    return {
      warriors: [],
      loading: false,
      error: '',
    }
  },
  methods: {
    async fetchWarriors() {
      this.loading = true
      this.error = ''
      try {
        const response = await api.get('/warriors/')
        // Список может прийти массивом или страницей с полем results
        this.warriors = Array.isArray(response.data) ? response.data : response.data.results
      } catch {
        this.error = 'Не удалось получить список. Проверьте, что backend запущен и CORS настроен.'
      } finally {
        this.loading = false
      }
    },
  },
  mounted() {
    this.fetchWarriors()
  },
}
</script>
