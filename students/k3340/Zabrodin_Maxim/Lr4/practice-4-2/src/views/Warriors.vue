<template>
  <div>
    <h1>Каталог воинов</h1>

    <v-btn color="primary" @click="fetchWarriors">
        Получить список воинов
    </v-btn>

    <p v-if="error">{{ error }}</p>
    <WarriorForm @created="fetchWarriors" />
    <WarriorList :warriors="warriors" />
  </div>
</template>

<script>
import axios from 'axios'
import WarriorList from '@/components/WarriorList.vue'
import WarriorForm from '@/components/WarriorForm.vue'

export default {
  components: {
    WarriorList,
    WarriorForm
    },

  data() {
    return {
      warriors: [],
      error: ''
    }
  },

  methods: {
    async fetchWarriors() {
      try {
        this.error = ''
        const response = await axios.get(
          'http://localhost:8000/warriors/list/'
        )
        this.warriors = response.data.results
      } catch (error) {
        this.error = 'Не удалось загрузить список'
      }
    }
  },

  mounted() {
    this.fetchWarriors()
  }
}
</script>