<template>
  <div>
    <h1>Воины</h1>
    <button v-on:click="fetchWarriors">Обновить список</button>
    <warrior-form @created="fetchWarriors" />
    <warrior-list v-bind:warriors="warriors" />
  </div>
</template>

<script>
import axios from 'axios'
import WarriorForm from '@/components/WarriorForm.vue'
import WarriorList from '@/components/WarriorList.vue'
import { API_URL } from '@/api'

export default {
  name: 'Warriors',
  components: { WarriorForm, WarriorList },
  data() {
    return {
      warriors: [],
    }
  },
  methods: {
    async fetchWarriors() {
      try {
        const response = await axios.get(`${API_URL}/warriors/list/`)
        // ListAPIView без пагинации возвращает массив, с пагинацией — { results: [...] }
        this.warriors = Array.isArray(response.data) ? response.data : response.data.results
      } catch (e) {
        alert('Ошибка')
      }
    },
  },
  mounted() {
    this.fetchWarriors()
  },
}
</script>
