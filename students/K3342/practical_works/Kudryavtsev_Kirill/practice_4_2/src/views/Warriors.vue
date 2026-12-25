<template>
  <h1>Воины</h1>
  <WarriorForm :loading="loading" @created="fetchWarriors" />
  <button type="button" class="refresh" :disabled="loading" @click="fetchWarriors">
    {{ loading ? 'Загрузка…' : 'Получить список воинов' }}
  </button>
  <p v-if="error" role="alert">{{ error }}</p>
  <WarriorList v-else-if="!loading" :warriors="warriors" />
</template>

<script>
import api from '@/api'
import WarriorForm from '@/components/WarriorForm.vue'
import WarriorList from '@/components/WarriorList.vue'

export default {
  components: { WarriorForm, WarriorList },
  data() {
    return { warriors: [], loading: false, error: '' }
  },
  mounted() {
    this.fetchWarriors()
  },
  methods: {
    async fetchWarriors() {
      this.loading = true
      this.error = ''
      try {
        const response = await api.get('/warriors/list/')
        this.warriors = response.data.results
      } catch {
        this.error = 'Не удалось получить список воинов. Проверьте соединение с сервером.'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>
