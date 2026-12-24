<template>
  <form @submit.prevent="create">
    <label>Имя
      <input v-model.trim="name" required maxlength="120" placeholder="Например, Анна">
    </label>
    <label>Раса
      <select v-model="race" required>
        <option value="" disabled>Выбрать</option>
        <option v-for="(label, code) in races" :key="code" :value="code">{{ label }}</option>
      </select>
    </label>
    <button :disabled="saving">{{ saving ? 'Сохранение…' : 'Создать' }}</button>
    <p v-if="error" role="alert">{{ error }}</p>
  </form>
</template>

<script>
import { api, races } from '../api'

export default {
  emits: ['created'],
  data() {
    return { name: '', race: '', saving: false, error: '', races }
  },
  methods: {
    async create() {
      if (this.saving) return
      if (!this.name.trim() || !this.race) {
        this.error = 'Укажите имя и выберите расу.'
        return
      }
      this.saving = true
      this.error = ''
      try {
        await api.post('/warrior/create1', { name: this.name.trim(), race: this.race })
        this.name = ''
        this.race = ''
        this.$emit('created')
      } catch (error) {
        this.error = error.response
          ? 'Ошибка ' + error.response.status + '. ' + Object.values(error.response.data).flat().join(' ')
          : 'Сервер недоступен. Проверьте запуск Django.'
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
