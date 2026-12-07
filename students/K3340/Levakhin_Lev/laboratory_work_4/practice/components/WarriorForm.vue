<script>
import axios from 'axios'

export default {
  name: 'WarriorForm',
  emits: ['created'],
  data: () => ({
    name: '', race: null, busy: false, error: '',
    choices: [
      { title: 'Student', value: 's' },
      { title: 'Developer', value: 'd' },
      { title: 'Teamlead', value: 't' },
    ],
  }),
  methods: {
    async submit() {
      if (!this.name.trim() || !this.race) return
      this.error = ''
      this.busy = true
      try {
        await axios.post('http://127.0.0.1:8001/warrior/create1', { name: this.name.trim(), race: this.race })
        this.name = ''
        this.race = null
        this.$emit('created')
      } catch {
        this.error = 'Не удалось добавить участника.'
      } finally {
        this.busy = false
      }
    },
  },
}
</script>

<template>
  <form @submit.prevent="submit">
    <v-text-field v-model="name" label="Имя" required maxlength="80" />
    <v-select v-model="race" :items="choices" label="Роль" />
    <p v-if="error" role="alert" class="mb-3">{{ error }}</p>
    <v-btn type="submit" color="primary" :disabled="!race" :loading="busy">Добавить</v-btn>
  </form>
</template>
