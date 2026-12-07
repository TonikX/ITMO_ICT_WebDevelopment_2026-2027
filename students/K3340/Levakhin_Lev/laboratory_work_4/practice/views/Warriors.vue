<script>
import axios from 'axios'
import WarriorForm from '../components/WarriorForm.vue'

export default {
  name: 'Warriors',
  components: { WarriorForm },
  data: () => ({
    warriors: [], error: '', loading: true,
    races: { s: 'Student', d: 'Developer', t: 'Teamlead' },
  }),
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      this.error = ''
      this.loading = true
      try {
        const response = await axios.get('http://127.0.0.1:8001/warriors/list/')
        this.warriors = response.data.results
      } catch {
        this.error = 'Не удалось загрузить список.'
      } finally {
        this.loading = false
      }
    },
  },
}
</script>

<template>
  <h1 class="mb-4">Участники</h1>
  <WarriorForm @created="load" />
  <p v-if="loading" class="mt-4">Загрузка…</p>
  <p v-else-if="error" class="mt-4" role="alert">{{ error }}</p>
  <ul v-else-if="warriors.length" class="mt-6 ml-4">
    <li v-for="warrior in warriors" :key="warrior.id">{{ warrior.name }} · {{ races[warrior.race] }}</li>
  </ul>
  <p v-else class="mt-4">Список пока пуст.</p>
</template>
