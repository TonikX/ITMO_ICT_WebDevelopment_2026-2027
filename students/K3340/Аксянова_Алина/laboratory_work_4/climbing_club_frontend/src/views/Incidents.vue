<template>
  <div>
    <h1 class="mb-4">Происшествия</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="mb-6">
      <v-card-title class="pa-5">
        Зарегистрированные происшествия
      </v-card-title>

      <v-table class="incidents-table">
        <thead>
          <tr>
            <th>Дата и время (МСК)</th>
            <th>Альпинист</th>
            <th>Группа</th>
            <th>Маршрут</th>
            <th class="text-center">Тип происшествия</th>
            <th class="text-center">Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="incident in incidents"
            :key="incident.id"
          >
            <td>{{ formatDate(incident.occurred_at) }}</td>

            <td>{{ incident.climber_name }}</td>

            <td>{{ getTeamName(incident.ascent_id) }}</td>

            <td>{{ getRouteName(incident.ascent_id) }}</td>

            <td class="text-center">
              <v-chip :color="getKindColor(incident.kind)">
                {{ getKind(incident.kind) }}
              </v-chip>
            </td>

            <td class="text-center">
              <v-btn
                color="primary"
                variant="tonal"
                @click="showDetails(incident)"
              >
                Подробнее
              </v-btn>
            </td>
          </tr>

          <tr v-if="!loading && !error && incidents.length === 0">
            <td colspan="6" class="text-center">
              Происшествия отсутствуют
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-dialog v-model="dialog" max-width="650">
      <v-card v-if="selectedIncident">
        <v-card-title class="pa-5">
          Информация о происшествии
        </v-card-title>

        <v-card-text>
          <p class="mb-3">
            <strong>Альпинист:</strong>
            {{ selectedIncident.climber_name }}
          </p>

          <p class="mb-3">
            <strong>Группа:</strong>
            {{ getTeamName(selectedIncident.ascent_id) }}
          </p>

          <p class="mb-3">
            <strong>Маршрут:</strong>
            {{ getRouteName(selectedIncident.ascent_id) }}
          </p>

          <p class="mb-3">
            <strong>Дата и время:</strong>
            {{ formatDate(selectedIncident.occurred_at) }}
          </p>

          <p class="mb-3">
            <strong>Тип происшествия:</strong>
            {{ getKind(selectedIncident.kind) }}
          </p>

          <v-divider class="my-4" />

          <h3 class="mb-3">Описание происшествия</h3>

          <p class="mb-4">
            {{ selectedIncident.details }}
          </p>

          <h3 class="mb-3">Комментарий о состоянии группы</h3>

          <p>
            {{ getAscent(selectedIncident.ascent_id)?.group_notes ||
              'Комментарий отсутствует' }}
          </p>
        </v-card-text>

        <v-card-actions>
          <v-spacer />

          <v-btn color="primary" @click="dialog = false">
            Закрыть
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api from '../api'

export default {
  name: 'Incidents',

  data() {
    return {
      incidents: [],
      ascents: [],
      teams: [],
      routes: [],
      selectedIncident: null,
      dialog: false,
      loading: true,
      error: ''
    }
  },

  mounted() {
    this.loadData()
  },

  methods: {
    async loadData() {
      try {
        const [incidents, ascents, teams, routes] =
          await Promise.all([
            api.get('api/incidents/'),
            api.get('api/ascents/'),
            api.get('api/teams/'),
            api.get('api/routes/')
          ])

        this.incidents = incidents.data
        this.ascents = ascents.data
        this.teams = teams.data
        this.routes = routes.data
      } catch (error) {
        this.error = 'Не удалось загрузить данные о происшествиях'
      } finally {
        this.loading = false
      }
    },

    getAscent(id) {
      return this.ascents.find(ascent => ascent.id === id)
    },

    getTeamName(ascentId) {
      const ascent = this.getAscent(ascentId)

      const team = this.teams.find(
        item => item.id === ascent?.team
      )

      return team ? team.name : '-'
    },

    getRouteName(ascentId) {
      const ascent = this.getAscent(ascentId)

      const route = this.routes.find(
        item => item.id === ascent?.route
      )

      return route ? route.name : '-'
    },

    getKind(kind) {
      const kinds = {
        injury: 'Травма',
        missing: 'Пропал без вести',
        fatality: 'Летальный исход',
        other: 'Другое'
      }

      return kinds[kind] || kind
    },

    getKindColor(kind) {
      const colors = {
        injury: 'warning',
        missing: 'error',
        fatality: 'error',
        other: 'primary'
      }

      return colors[kind] || 'grey'
    },

    formatDate(date) {
      return new Date(date).toLocaleString('ru-RU', {
        timeZone: 'Europe/Moscow',
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    },

    showDetails(incident) {
      this.selectedIncident = incident
      this.dialog = true
    }
  }
}
</script>

<style scoped>
.incidents-table :deep(th) {
  font-size: 16px;
  font-weight: 600;
  padding: 18px 20px;
}

.incidents-table :deep(td) {
  font-size: 16px;
  padding: 20px;
  vertical-align: middle;
}

.incidents-table :deep(.v-chip) {
  font-size: 14px;
}

.incidents-table :deep(.v-btn) {
  width: 130px;
  font-size: 14px;
}
</style>