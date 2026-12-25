<template>
  <form @submit.prevent="createWarrior">
    <h2>Создание воина</h2>

    <input
      v-model="warrior.name"
      placeholder="Имя"
      required
    >

    <select v-model="warrior.race" required>
      <option value="">Выберите расу</option>
      <option value="s">Student</option>
      <option value="d">Developer</option>
      <option value="t">Teamlead</option>
    </select>

    <button type="submit" :disabled="saving">Создать</button>

    <p v-if="error">{{ error }}</p>
  </form>
</template>

<script>
import axios from 'axios'

export default {
  emits: ['created'],

  data() {
    return {
      warrior: {
        name: '',
        race: ''
      },
      error: '',
      saving: false
    }
  },

  methods: {
    async createWarrior() {
      this.saving = true
      this.error = ''

      try {
        await axios.post(
          'http://localhost:8000/warrior/create1',
          this.warrior
        )

        this.warrior = { name: '', race: '' }
        this.$emit('created')
      } catch (error) {
        this.error = 'Не удалось создать воина'
      } finally {
        this.saving = false
      }
    }
  }
}
</script>