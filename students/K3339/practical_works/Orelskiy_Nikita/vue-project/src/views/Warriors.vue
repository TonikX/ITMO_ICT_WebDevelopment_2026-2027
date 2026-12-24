<template>
  <h1>Воины</h1>
  <WarriorForm @created="load" />
  <section>
    <button :disabled="loading" @click="load">
      {{ loading ? 'Загрузка…' : 'Получить список воинов' }}
    </button>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-if="count > warriors.length">Показано {{ warriors.length }} из {{ count }}.</p>
    <WarriorList v-if="warriors.length || (!loading && !error)" :warriors="warriors" />
  </section>
</template>

<script>
import { api } from '../api'
import WarriorForm from '../components/WarriorForm.vue'
import WarriorList from '../components/WarriorList.vue'

export default {
  components: { WarriorForm, WarriorList },
  data() {
    return { warriors: [], count: 0, loading: false, error: '', requestId: 0 }
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      const current = ++this.requestId
      this.loading = true
      this.error = ''
      try {
        const { data } = await api.get('/warriors/list/')
        if (current !== this.requestId) return
        if (!Array.isArray(data.results)) throw new Error('results')
        this.warriors = data.results
        this.count = data.count
      } catch {
        if (current === this.requestId) this.error = 'Не удалось получить список. Проверьте запуск сервера и CORS.'
      } finally {
        if (current === this.requestId) this.loading = false
      }
    }
  }
}
</script>
