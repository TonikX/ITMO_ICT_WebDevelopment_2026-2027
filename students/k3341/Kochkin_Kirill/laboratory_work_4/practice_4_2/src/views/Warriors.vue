<template>
  <h1>Список воинов</h1>

  <button @click="fetchWarriors">Обновить список</button>
  <p v-if="error">{{ error }}</p>

  <WarriorForm @created="fetchWarriors" />
  <WarriorList :warriors="warriors" />
</template>

<script>
import axios from 'axios'
import WarriorList from '../components/WarriorList.vue'
import WarriorForm from '../components/WarriorForm.vue'

export default {
  components: { WarriorList, WarriorForm },

  data() {
    return {
      warriors: [],
      error: '',
    }
  },

  methods: {
    async fetchWarriors() {
      this.error = ''

      try {
        const response = await axios.get('/war/warriors/list/')
        this.warriors = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить список воинов'
        console.error(error)
      }
    },
  },

  mounted() {
    this.fetchWarriors()
  },
}
</script>