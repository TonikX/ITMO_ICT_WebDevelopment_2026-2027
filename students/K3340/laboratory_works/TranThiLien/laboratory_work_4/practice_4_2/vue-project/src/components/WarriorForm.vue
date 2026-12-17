<template>
  <form class="warrior-form" @submit.prevent="createWarrior">
    <h3>Новый воин</h3>
    <input v-model="warrior.name" type="text" placeholder="Имя" required />
    <select v-model="warrior.race" required>
      <option disabled value="">Раса</option>
      <option value="s">Студент</option>
      <option value="d">Разработчик</option>
      <option value="t">Тимлид</option>
    </select>
    <input v-model.number="warrior.level" type="number" min="0" placeholder="Уровень" />
    <button type="submit">Создать</button>
    <p v-if="error" class="error">{{ error }}</p>
  </form>
</template>

<script>
import axios from 'axios'
import { API_URL } from '@/api'

const empty = () => ({ name: '', race: '', level: 0 })

export default {
  name: 'WarriorForm',
  emits: ['created'],
  data() {
    return {
      warrior: empty(),
      error: '',
    }
  },
  methods: {
    async createWarrior() {
      this.error = ''
      try {
        // POST /war/warriors/create/ — WarriorCreateAPIView (поля name, race, level, profession)
        await axios.post(`${API_URL}/warriors/create/`, this.warrior)
        this.warrior = empty()
        this.$emit('created')
      } catch (e) {
        this.error = 'Ошибка: ' + JSON.stringify(e.response?.data || e.message)
      }
    },
  },
}
</script>

<style scoped>
.warrior-form {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
  margin: 16px 0;
}
.warrior-form h3,
.error {
  width: 100%;
  margin: 0;
}
.warrior-form input[type='number'] {
  width: 100px;
}
.error {
  color: #b3261e;
}
</style>
