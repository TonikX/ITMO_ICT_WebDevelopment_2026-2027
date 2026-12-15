<template>
  <v-card>
    <v-card-title>Создание воина</v-card-title>
    <v-card-text>
      <v-form @submit.prevent="createWarrior">
        <v-text-field
          v-model="warrior.name"
          label="Имя"
          maxlength="120"
          counter
          required
        />
        <v-select v-model="warrior.race" :items="races" label="Раса" required />
        <v-text-field v-model.number="warrior.level" label="Уровень" type="number" min="0" />

        <v-alert v-if="error" type="error" class="mb-4" role="alert">{{ error }}</v-alert>

        <v-btn type="submit" color="success" :loading="saving" :disabled="!canSubmit">
          Создать
        </v-btn>
      </v-form>
    </v-card-text>
  </v-card>
</template>

<script>
import { api, RACES } from '@/api'

const emptyWarrior = () => ({ name: '', race: null, level: 0 })

export default {
  name: 'WarriorForm',
  emits: ['created'],
  data() {
    return {
      warrior: emptyWarrior(),
      races: RACES,
      saving: false,
      error: '',
    }
  },
  computed: {
    canSubmit() {
      return this.warrior.name.trim() && this.warrior.race && !this.saving
    },
  },
  methods: {
    async createWarrior() {
      this.saving = true
      this.error = ''
      try {
        await api.post('/warriors/', {
          name: this.warrior.name.trim(),
          race: this.warrior.race,
          level: this.warrior.level || 0,
        })
        this.warrior = emptyWarrior()
        this.$emit('created')
      } catch (err) {
        this.error = err.response
          ? `Ошибка ${err.response.status}: ${JSON.stringify(err.response.data)}`
          : 'Сервер недоступен. Проверьте backend и CORS.'
      } finally {
        this.saving = false
      }
    },
  },
}
</script>
