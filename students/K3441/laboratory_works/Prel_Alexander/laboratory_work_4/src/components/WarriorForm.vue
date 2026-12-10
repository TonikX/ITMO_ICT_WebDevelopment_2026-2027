<script>
import { api, errorMessage } from '../session.js'
export default {
  emits: ['created'],
  data() { return { name: '', race: 's', error: '', busy: false } },
  methods: {
    async create() {
      this.busy = true
      this.error = ''
      try {
        await api.post('practice/warriors/', { name: this.name.trim(), race: this.race, level: 0 })
        this.name = ''
        this.$emit('created')
      } catch (error) { this.error = errorMessage(error) }
      finally { this.busy = false }
    },
  },
}
</script>
<template><form @submit.prevent="create">
  <h2>Добавить воина</h2>
  <label>Имя воина<input v-model.trim="name" required maxlength="120"></label>
  <label>Раса<select aria-label="Раса" v-model="race"><option value="s">Student</option><option value="d">Developer</option><option value="t">Teamlead</option></select></label>
  <v-btn class="action" type="submit" :disabled="busy || !name">Создать</v-btn>
  <p v-if="error" role="alert">{{ error }}</p>
</form></template>
