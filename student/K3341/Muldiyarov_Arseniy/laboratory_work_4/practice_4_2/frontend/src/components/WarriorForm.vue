<template>
  <v-card variant="outlined" class="pa-5 my-5">
    <h2 class="text-h6 mb-4">Добавление воина</h2>
    <form @submit.prevent="createWarrior">
      <v-text-field v-model="warrior.name" label="Имя" maxlength="120" required
                    variant="outlined" />
      <v-select v-model="warrior.race" :items="races" item-title="label" item-value="value"
                label="Раса" required variant="outlined" />
      <v-btn type="submit" color="indigo-darken-2" :loading="saving"
             :disabled="!warrior.name.trim() || !warrior.race">Создать</v-btn>
      <v-alert v-if="error" type="error" class="mt-3">{{ error }}</v-alert>
    </form>
  </v-card>
</template>
<script>
import api from '@/api'

export default {
  name: 'WarriorForm',
  emits: ['created'],
  data() {
    return {
      warrior: { name: '', race: '' },
      races: [
        { label: 'student', value: 's' },
        { label: 'developer', value: 'd' },
        { label: 'teamlead', value: 't' },
      ],
      saving: false,
      error: '',
    }
  },
  methods: {
    async createWarrior() {
      if (this.saving || !this.warrior.name.trim() || !this.warrior.race) return
      this.saving = true
      this.error = ''
      try {
        await api.post('/warrior/create1', { name: this.warrior.name.trim(), race: this.warrior.race })
        this.warrior = { name: '', race: '' }
        this.$emit('created')
      } catch (e) {
        this.error = e.response ? `Ошибка ${e.response.status}: ${JSON.stringify(e.response.data)}`
          : 'Сервер недоступен. Проверьте backend и CORS.'
      } finally {
        this.saving = false
      }
    },
  },
}
</script>
