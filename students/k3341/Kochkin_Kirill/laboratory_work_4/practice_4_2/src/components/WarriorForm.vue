<template>
  <form @submit.prevent="createWarrior">
    <h2>Добавить воина</h2>

    <label>
      Имя
      <input v-model.trim="name" required maxlength="120" />
    </label>

    <label>
      Раса
      <select v-model="race" required>
        <option disabled value="">Выбери расу</option>
        <option value="s">Студент</option>
        <option value="d">Разработчик</option>
        <option value="t">Тимлид</option>
      </select>
    </label>

    <button type="submit">Создать</button>
    <p v-if="error">{{ error }}</p>
  </form>
</template>

<script>
import axios from 'axios'

export default {
  emits: ['created'],

  data() {
    return {
      name: '',
      race: '',
      error: '',
    }
  },

  methods: {
    async createWarrior() {
      this.error = ''

      try {
        await axios.post('/war/warriors/list/', {
          name: this.name,
          race: this.race,
        })

        this.name = ''
        this.race = ''
        this.$emit('created')
      } catch (error) {
        this.error = 'Не удалось создать воина'
        console.error(error)
      }
    },
  },
}
</script>