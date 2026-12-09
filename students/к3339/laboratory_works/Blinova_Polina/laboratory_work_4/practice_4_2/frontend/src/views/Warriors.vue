<script>
import WarriorForm from '../components/WarriorForm.vue'
import WarriorList from '../components/WarriorList.vue'
import { api, errorMessage } from '../warriorApi.js'

export default {
  components: { WarriorForm, WarriorList },
  data() {
    return { warriors: [], error: '', loading: false, sequence: 0 }
  },
  methods: {
    async fetchWarriors() {
      const current = ++this.sequence
      this.error = ''
      this.loading = true
      try {
        const { data } = await api.get('/warriors/list/')
        if (current === this.sequence) this.warriors = data.results
      } catch (error) {
        if (current === this.sequence) this.error = errorMessage(error)
      } finally {
        if (current === this.sequence) this.loading = false
      }
    },
  },
  mounted() {
    this.fetchWarriors()
  },
}
</script>

<template>
  <h1>Портал информации о воинах в онлайн-РПГ</h1>
  <warrior-form @created="fetchWarriors" />
  <v-btn @click="fetchWarriors" :loading="loading" class="mb-4">Получить список воинов</v-btn>
  <p v-if="error" role="alert">{{ error }}</p>
  <warrior-list v-else :warriors="warriors" />
</template>
