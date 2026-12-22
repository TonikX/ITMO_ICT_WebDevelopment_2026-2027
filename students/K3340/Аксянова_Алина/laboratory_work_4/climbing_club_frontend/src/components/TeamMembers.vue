<template>
  <v-card class="mb-6">
    <v-card-title class="d-flex align-center">
      Состав группы «{{ team.name }}»

      <v-spacer />

      <v-btn
        icon="mdi-close"
        variant="text"
        @click="$emit('close')"
      />
    </v-card-title>

    <v-card-text>
      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>

      <v-table class="mb-6">
        <thead>
          <tr>
            <th>ФИО альпиниста</th>
            <th>Статус</th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="member in team.memberships"
            :key="member.id"
          >
            <td>{{ member.climber_name }}</td>

            <td>
              {{ getOutcome(member.outcome) }}
            </td>

            <td>
              <v-btn
                icon="mdi-delete"
                color="error"
                variant="text"
                size="small"
                title="Удалить из группы"
                :disabled="locked"
                @click="confirmDelete(member)"
              />
            </td>
          </tr>

          <tr v-if="team.memberships.length === 0">
            <td colspan="3" class="text-center">
              В группе пока нет участников
            </td>
          </tr>
        </tbody>
      </v-table>

      <v-alert v-if="locked" type="info">
        После начала восхождения состав группы нельзя изменить.
      </v-alert>

      <v-form v-else @submit.prevent="addMember">
        <v-select
          v-model="selectedClimber"
          :items="availableClimbers"
          item-title="full_name"
          item-value="id"
          label="Альпинист"
          no-data-text="Нет доступных альпинистов"
        />

        <v-btn
          type="submit"
          color="primary"
          :disabled="!selectedClimber"
        >
          Добавить участника
        </v-btn>
      </v-form>
    </v-card-text>

    <v-dialog v-model="dialog" max-width="450">
      <v-card>
        <v-card-title>Удаление участника</v-card-title>

        <v-card-text>
          Удалить альпиниста
          «{{ memberToDelete?.climber_name }}»
          из группы?
        </v-card-text>

        <v-card-actions>
          <v-spacer />

          <v-btn @click="dialog = false">
            Отмена
          </v-btn>

          <v-btn color="error" @click="deleteMember">
            Удалить
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-card>
</template>

<script>
import api from '../api'

export default {
  name: 'TeamMembers',

  props: {
    team: Object
  },

  emits: ['updated', 'close'],

  data() {
    return {
      climbers: [],
      selectedClimber: null,
      memberToDelete: null,
      dialog: false,
      error: ''
    }
  },

  computed: {
    availableClimbers() {
      const ids = this.team.memberships.map(
        member => member.climber
      )

      return this.climbers.filter(
        climber => !ids.includes(climber.id)
      )
    },

    locked() {
      return this.team.memberships.some(
        member => member.outcome !== 'planned'
      )
    }
  },

  mounted() {
    this.loadClimbers()
  },

  methods: {
    async loadClimbers() {
      try {
        const response = await api.get('api/climbers/')
        this.climbers = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить альпинистов'
      }
    },

    getOutcome(outcome) {
      const outcomes = {
        planned: 'Запланировано',
        started: 'Вышел',
        summited: 'Достиг вершины',
        unsuccessful: 'Не достиг вершины',
        absent: 'Не вышел'
      }

      return outcomes[outcome] || outcome
    },

    async addMember() {
      this.error = ''

      if (!this.selectedClimber || this.locked) {
        return
      }

      try {
        await api.post('api/memberships/', {
          team: this.team.id,
          climber: this.selectedClimber
        })

        this.selectedClimber = null
        this.$emit('updated')
      } catch (error) {
        this.error = 'Не удалось добавить участника'
      }
    },

    confirmDelete(member) {
      this.memberToDelete = member
      this.dialog = true
    },

    async deleteMember() {
      this.error = ''

      try {
        await api.delete(
          `api/memberships/${this.memberToDelete.id}/`
        )

        this.$emit('updated')
      } catch (error) {
        this.error = error.response?.data?.detail ||
          'Не удалось удалить участника'
      } finally {
        this.dialog = false
        this.memberToDelete = null
      }
    }
  }
}
</script>