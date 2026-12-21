<template>
  <form @submit.prevent="createWarrior">
    <h2>Новый воин</h2>
    <div class="fields">
      <label>
        Имя
        <input v-model.trim="name" required maxlength="120">
      </label>
      <label>
        Раса
        <select v-model="race" required>
          <option value="" disabled>Выберите расу</option>
          <option value="s">student</option>
          <option value="d">developer</option>
          <option value="t">teamlead</option>
        </select>
      </label>
      <button :disabled="saving || loading">{{ saving ? 'Сохранение…' : 'Создать' }}</button>
    </div>
    <p v-if="error" role="alert">{{ error }}</p>
  </form>
</template>

<script>
import api from '@/api'

export default {
  props: { loading: Boolean },
  emits: ['created'],
  data() {
    return { name: '', race: '', saving: false, error: '' }
  },
  methods: {
    async createWarrior() {
      if (this.saving || this.loading) return
      this.saving = true
      this.error = ''
      try {
        await api.post('/warrior/create1', { name: this.name, race: this.race })
        this.name = ''
        this.race = ''
        this.$emit('created')
      } catch (error) {
        const fields = error.response?.data
        this.error = fields?.name?.[0] || fields?.race?.[0] || 'Не удалось сохранить воина.'
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
