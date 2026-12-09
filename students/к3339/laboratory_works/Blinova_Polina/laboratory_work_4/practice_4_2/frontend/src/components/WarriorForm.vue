<script>
import { api, errorMessage } from '../warriorApi.js'

export default {
  emits: ['created'],
  data() {
    return { name: '', race: '', saving: false, error: '' }
  },
  methods: {
    async createWarrior() {
      if (this.saving) return
      this.error = ''
      if (!this.name.trim()) {
        this.error = 'Укажите непустое имя.'
        return
      }
      this.saving = true
      try {
        await api.post('/warrior/create1', { name: this.name.trim(), race: this.race })
        this.name = ''
        this.race = ''
        this.$emit('created')
      } catch (error) {
        this.error = errorMessage(error)
      } finally {
        this.saving = false
      }
    },
  },
}
</script>

<template>
  <form @submit.prevent="createWarrior">
    <fieldset :disabled="saving" class="pa-4 my-4">
      <legend>Создание воина</legend>
      <label>Имя <input v-model="name" required maxlength="120"></label>
      <label>Раса
        <select v-model="race" required>
          <option value="" disabled>Выберите расу</option>
          <option value="s">student</option>
          <option value="d">developer</option>
          <option value="t">teamlead</option>
        </select>
      </label>
      <v-btn type="submit" :loading="saving" variant="tonal">Создать</v-btn>
    </fieldset>
    <p v-if="error" role="alert">{{ error }}</p>
  </form>
</template>

<style scoped>
label { display: block; margin-bottom: 12px; }
input, select { border: 1px solid #536078; padding: 5px 8px; margin-left: 8px; }
</style>
