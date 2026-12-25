<template>
  <v-card>
    <v-card-title class="pa-5">
      Завершение восхождения
    </v-card-title>

    <v-card-text>
      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>

      <p class="mb-4">
        <strong>Группа:</strong> {{ team.name }}
      </p>

      <v-form @submit.prevent="finishAscent">
        <v-text-field
          v-model="actualEnd"
          label="Фактическое окончание восхождения (МСК)"
          type="datetime-local"
          required
        />

        <h3 class="mb-4">Результаты участников</h3>

        <div
          v-for="member in startedMembers"
          :key="member.id"
        >
          <v-select
            v-model="results[member.id]"
            :items="outcomes"
            item-title="title"
            item-value="value"
            :label="member.climber_name"
            required
          />
        </div>

        <v-divider class="my-4" />

        <h3 class="mb-4">Происшествия</h3>

        <v-card
          v-for="(incident, index) in incidents"
          :key="index"
          variant="outlined"
          class="mb-4 pa-4"
        >
          <div class="d-flex align-center mb-3">
            <h4>Происшествие №{{ index + 1 }}</h4>

            <v-spacer />

            <v-btn
              icon="mdi-delete"
              color="error"
              variant="text"
              size="small"
              @click="removeIncident(index)"
            />
          </div>

          <v-select
            v-model="incident.membership"
            :items="startedMembers"
            item-title="climber_name"
            item-value="id"
            label="Участник"
          />

          <v-select
            v-model="incident.kind"
            :items="incidentKinds"
            item-title="title"
            item-value="value"
            label="Тип происшествия"
          />

          <v-text-field
            v-model="incident.occurred_at"
            label="Дата и время происшествия (МСК)"
            type="datetime-local"
          />

          <v-textarea
            v-model="incident.details"
            label="Описание происшествия"
            rows="3"
          />
        </v-card>

        <v-btn
          color="primary"
          variant="outlined"
          prepend-icon="mdi-plus"
          class="mb-5"
          @click="addIncident"
        >
          Добавить происшествие
        </v-btn>

        <v-textarea
          v-model="groupNotes"
          label="Комментарий о состоянии группы"
          rows="3"
        />

        <v-btn
          type="submit"
          color="primary"
          :loading="saving"
        >
          Завершить восхождение
        </v-btn>

        <v-btn
          variant="outlined"
          class="ml-3"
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
  name: 'AscentFinish',

  props: {
    ascent: Object,
    team: Object
  },

  emits: ['saved', 'close'],

  data() {
    return {
      actualEnd: '',
      results: {},
      incidents: [],
      groupNotes: '',
      error: '',
      saving: false,

      outcomes: [
        {
          title: 'Достиг вершины',
          value: 'summited'
        },
        {
          title: 'Не достиг вершины',
          value: 'unsuccessful'
        }
      ],

      incidentKinds: [
        {
          title: 'Травма',
          value: 'injury'
        },
        {
          title: 'Пропал без вести',
          value: 'missing'
        },
        {
          title: 'Летальный исход',
          value: 'fatality'
        },
        {
          title: 'Другое',
          value: 'other'
        }
      ]
    }
  },

  computed: {
    startedMembers() {
      return this.team.memberships.filter(
        member => member.outcome === 'started'
      )
    }
  },

  methods: {
    addIncident() {
      this.incidents.push({
        membership: null,
        kind: null,
        occurred_at: '',
        details: ''
      })
    },

    removeIncident(index) {
      this.incidents.splice(index, 1)
    },

    async finishAscent() {
      if (this.saving) return

      this.error = ''

      if (!this.actualEnd) {
        this.error = 'Укажите время окончания восхождения'
        return
      }

      const start = new Date(this.ascent.actual_start)
      const end = new Date(this.actualEnd + '+03:00')

      if (end <= start) {
        this.error = 'Окончание должно быть позже начала'
        return
      }

      for (const member of this.startedMembers) {
        if (!this.results[member.id]) {
          this.error = 'Укажите результат каждого участника'
          return
        }
      }

      for (const incident of this.incidents) {
        if (
          !incident.membership ||
          !incident.kind ||
          !incident.occurred_at ||
          !incident.details.trim()
        ) {
          this.error = 'Заполните все поля происшествия'
          return
        }

        const time = new Date(incident.occurred_at + '+03:00')

        if (time < start || time > end) {
          this.error = 'Происшествие должно попадать в период восхождения'
          return
        }
      }

      if (this.incidents.length > 0 && !this.groupNotes.trim()) {
        this.error = 'Добавьте комментарий о состоянии группы'
        return
      }

      const results = this.startedMembers.map(member => ({
        membership: member.id,
        outcome: this.results[member.id]
      }))

      const incidents = this.incidents.map(incident => ({
        membership: incident.membership,
        kind: incident.kind,
        occurred_at: incident.occurred_at + '+03:00',
        details: incident.details
      }))

      this.saving = true

      try {
        await api.post(
          `api/ascents/${this.ascent.id}/finish/`,
          {
            actual_end: this.actualEnd + '+03:00',
            results: results,
            incidents: incidents,
            group_notes: this.groupNotes
          }
        )

        this.$emit('saved')
      } catch (error) {
        const data = error.response?.data

        if (data && typeof data === 'object') {
          this.error = Object.values(data).flat().join(' ')
        } else {
          this.error = 'Не удалось завершить восхождение'
        }
      } finally {
        this.saving = false
      }
    }
  }
}
</script>