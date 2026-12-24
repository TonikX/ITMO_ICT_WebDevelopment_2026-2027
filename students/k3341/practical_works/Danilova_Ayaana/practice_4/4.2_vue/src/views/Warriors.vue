<template>
  <div class="app">
    <h1>Портал информации о воинах в онлайн-РПГ</h1>
    <button @click="fetchWarriors">Получить список воинов</button>
    <p v-if="error" role="alert">{{ error }}</p>
    <warrior-form @created="fetchWarriors" />
    <warrior-list :warriors="warriors" />
  </div>
</template>

<script>
import WarriorForm from '@/components/WarriorForm.vue'
import WarriorList from '@/components/WarriorList.vue'
import axios from 'axios'

export default {
  name: 'WarriorsView',
  components: { WarriorForm, WarriorList },
  data() {
    return { warriors: [], error: '' }
  },
  methods: {
    async fetchWarriors() {
      this.error = ''
      try {
        const response = await axios.get('http://localhost:8000/warriors/list/')
        this.warriors = response.data.results
      } catch (e) {
        this.error = 'Не удалось получить список воинов. Проверьте backend и CORS.'
      }
    }
  },
  mounted() {
    this.fetchWarriors()
  }
}
</script>

<style scoped>
.app { max-width: 640px; margin: 0 auto; padding: 1rem; }
</style>
