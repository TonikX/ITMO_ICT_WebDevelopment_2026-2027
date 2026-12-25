<template>
  <h1 class="text-h4 mb-4">Портал информации о воинах</h1>
  <warrior-form @created="fetchWarriors" />
  <div class="d-flex align-center justify-space-between mb-3">
    <h2 class="text-h6">Список воинов</h2>
    <v-btn variant="outlined" color="indigo-darken-2" :loading="loading" @click="fetchWarriors">Получить список</v-btn>
  </div>
  <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>
  <warrior-list v-else-if="!loading" :warriors="warriors" />
  <v-progress-linear v-else indeterminate color="indigo" />
  <p v-if="count > warriors.length" class="text-caption">Показано {{ warriors.length }} из {{ count }} (первая страница)</p>
</template>
<script>
import WarriorForm from '@/components/WarriorForm.vue'
import WarriorList from '@/components/WarriorList.vue'
import api from '@/api'

export default {
  components: { WarriorForm, WarriorList },
  data() { return { warriors: [], count: 0, error: '', loading: false } },
  async mounted() { await this.fetchWarriors() },
  methods: {
    async fetchWarriors() {
      this.loading = true
      this.error = ''
      try {
        const response = await api.get('/warriors/list/')
        this.warriors = response.data.results
        this.count = response.data.count
      } catch (e) {
        this.error = 'Не удалось получить список воинов. Проверьте backend и CORS.'
      } finally {
        this.loading = false
      }
    },
  },
}
</script>
