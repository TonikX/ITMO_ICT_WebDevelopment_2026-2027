<template>
  <v-card>
    <v-card-title class="pa-5">
      Регистрация начала восхождения
    </v-card-title>

    <v-card-text>
      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>

      <p class="mb-4">
        <strong>Группа:</strong> {{ team.name }}
      </p>

      <v-form @submit.prevent="startAscent">
        <v-text-field
          v-model="actualStart"
          label="Фактическое начало восхождения (МСК)"
          type="datetime-local"
          required
        />

        <h3 class="mb-2">Вышедшие участники</h3>

        <v-checkbox
          v-for="member in team.memberships"
          :key="member.id"
          v-model="selectedMembers"
          :label="member.climber_name"
          :value="member.id"
          color="primary"
          hide-details
        />

        <v-btn
          type="submit"
          color="primary"
          class="mt-4"
          :loading="saving"
        >
          Зарегистрировать начало
        </v-btn>

        <v-btn
          variant="outlined"
          class="mt-4 ml-3"
          :disabled="saving"
          @click="$emit('close')"
        >
          Отмена
        </v-btn>
      </v-form>
    </v-card-text>
  </v-card>
</template>

<script>
import api from '../api'

export default {
  name: 'AscentStart',

  props: {
    ascent: Object,
    team: Object
  },

  emits: ['saved', 'close'],

  data() {
    return {
      actualStart: '',
      selectedMembers: [],
      error: '',
      saving: false
    }
  },

  methods: {
    async startAscent() {
      if (this.saving) return

      this.error = ''

      if (!this.actualStart) {
        this.error = 'Укажите дату и время начала восхождения'
        return
      }

      if (this.selectedMembers.length === 0) {
        this.error = 'Выберите хотя бы одного участника'
        return
      }

      this.saving = true

      try {
        await api.post(
          `api/ascents/${this.ascent.id}/start/`,
          {
            actual_start: this.actualStart + '+03:00',
            started_memberships: this.selectedMembers
          }
        )

        this.$emit('saved')
      } catch (error) {
        this.error = 'Не удалось зарегистрировать начало восхождения'
      } finally {
        this.saving = false
      }
    }
  }
}
</script>