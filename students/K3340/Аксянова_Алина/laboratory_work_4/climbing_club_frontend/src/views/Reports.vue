<template>
  <div>
    <h1 class="mb-4">Отчёты</h1>

    <v-card class="mb-6">
      <v-card-title class="pa-5">
        Выбор периода
      </v-card-title>

      <v-card-text>
        <v-alert v-if="error" type="error" class="mb-4">
          {{ error }}
        </v-alert>

        <v-form @submit.prevent="loadReports">
          <v-row>
            <v-col cols="12" md="6">
              <v-text-field
                v-model="dateFrom"
                label="Дата начала"
                type="date"
                required
              />
            </v-col>

            <v-col cols="12" md="6">
              <v-text-field
                v-model="dateTo"
                label="Дата окончания"
                type="date"
                required
              />
            </v-col>
          </v-row>

          <v-btn
            type="submit"
            color="primary"
            :loading="loading"
          >
            Сформировать отчёт
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>

    <template v-if="report">
      <h2 class="mb-4">
        Отчёт за период с {{ formatDay(report.date_from) }}
        по {{ formatDay(report.date_to) }}
      </h2>

      <v-card class="mb-6">
        <v-card-title class="pa-5">
          Отчёт по горам и группам
        </v-card-title>

        <v-table class="reports-table">
          <thead>
            <tr>
              <th>Гора</th>
              <th>Группа</th>
              <th>Начало восхождения (МСК)</th>
              <th class="text-center">
                Количество участников
              </th>
            </tr>
          </thead>

          <tbody>
            <template
              v-for="mountain in report.mountains"
              :key="mountain.mountain_id"
            >
              <tr
                v-for="group in mountain.groups"
                :key="group.ascent_id"
              >
                <td>{{ mountain.mountain_name }}</td>
                <td>{{ group.team_name }}</td>
                <td>{{ formatDate(group.actual_start) }}</td>

                <td class="text-center">
                  {{ group.member_count }}
                </td>
              </tr>

              <tr v-if="mountain.groups.length === 0">
                <td>{{ mountain.mountain_name }}</td>
                <td>Нет восхождений</td>
                <td>-</td>
                <td class="text-center">0</td>
              </tr>
            </template>
          </tbody>
        </v-table>

        <v-divider />

        <v-card-text class="text-body-1 pa-5">
          <strong>Общее количество участий:</strong>
          {{ report.total_participations }}
        </v-card-text>
      </v-card>

      <v-card class="mb-6">
        <v-card-title class="pa-5">
          Альпинисты, участвовавшие в восхождениях
        </v-card-title>

        <v-table class="reports-table">
          <thead>
            <tr>
              <th>ФИО</th>
              <th>Клуб</th>
              <th>Адрес</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="climber in climbers"
              :key="climber.id"
            >
              <td>{{ climber.full_name }}</td>
              <td>{{ getClubName(climber.club) }}</td>
              <td>{{ climber.address }}</td>
            </tr>

            <tr v-if="climbers.length === 0">
              <td colspan="3" class="text-center">
                За выбранный период участники отсутствуют
              </td>
            </tr>
          </tbody>
        </v-table>

        <v-divider />

        <v-card-text class="text-body-1 pa-5">
          <strong>Количество альпинистов:</strong>
          {{ climbers.length }}
        </v-card-text>
      </v-card>

      <v-card class="mb-6">
        <v-card-title class="pa-5">
          Восхождения за выбранный период
        </v-card-title>

        <v-table class="reports-table">
          <thead>
            <tr>
              <th>Группа</th>
              <th>Маршрут</th>
              <th>Фактическое начало</th>
              <th>Фактическое окончание</th>
              <th class="text-center">Результат</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="ascent in ascents"
              :key="ascent.id"
            >
              <td>{{ getTeamName(ascent.team) }}</td>
              <td>{{ getRouteName(ascent.route) }}</td>
              <td>{{ formatDate(ascent.actual_start) }}</td>
              <td>{{ formatDate(ascent.actual_end) }}</td>

              <td class="text-center">
                <v-chip :color="getStatusColor(ascent)">
                  {{ getStatus(ascent) }}
                </v-chip>
              </td>
            </tr>

            <tr v-if="ascents.length === 0">
              <td colspan="5" class="text-center">
                За выбранный период восхождения отсутствуют
              </td>
            </tr>
          </tbody>
        </v-table>

        <v-divider />

        <v-card-text class="text-body-1 pa-5">
          <strong>Количество восхождений:</strong>
          {{ ascents.length }}
        </v-card-text>
      </v-card>
    </template>
  </div>
</template>

<script>
import api from '../api'

export default {
  name: 'Reports',

  data() {
    return {
      dateFrom: '',
      dateTo: '',
      report: null,
      climbers: [],
      ascents: [],
      teams: [],
      routes: [],
      clubs: [],
      loading: false,
      error: ''
    }
  },

  methods: {
    async loadReports() {
      if (this.loading) return

      this.error = ''
      this.report = null

      if (!this.dateFrom || !this.dateTo) {
        this.error = 'Укажите начало и конец периода'
        return
      }

      if (this.dateFrom > this.dateTo) {
        this.error = 'Дата окончания не может быть раньше даты начала'
        return
      }

      this.loading = true

      const params = {
        date_from: this.dateFrom,
        date_to: this.dateTo
      }

      try {
        const [report, climbers, ascents, teams, routes, clubs] =
          await Promise.all([
            api.get('api/mountains/report/', { params }),
            api.get('api/climbers/by-period/', { params }),
            api.get('api/ascents/by-period/', { params }),
            api.get('api/teams/'),
            api.get('api/routes/'),
            api.get('api/clubs/')
          ])

        this.report = report.data
        this.climbers = climbers.data
        this.ascents = ascents.data
        this.teams = teams.data
        this.routes = routes.data
        this.clubs = clubs.data
      } catch (error) {
        this.error = 'Не удалось сформировать отчёт'
      } finally {
        this.loading = false
      }
    },

    getClubName(id) {
      const club = this.clubs.find(item => item.id === id)
      return club ? club.name : '-'
    },

    getTeamName(id) {
      const team = this.teams.find(item => item.id === id)
      return team ? team.name : '-'
    },

    getRouteName(id) {
      const route = this.routes.find(item => item.id === id)
      return route ? route.name : '-'
    },

    formatDay(date) {
      return date.split('-').reverse().join('.')
    },

    formatDate(date) {
      if (!date) return '-'

      return new Date(date).toLocaleString('ru-RU', {
        timeZone: 'Europe/Moscow',
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    },

    getStatus(ascent) {
      if (ascent.outcome === 'summited') {
        return 'Вершина достигнута'
      }

      if (ascent.outcome === 'unsuccessful') {
        return 'Вершина не достигнута'
      }

      if (ascent.outcome === 'cancelled') {
        return 'Отменено'
      }

      return 'В процессе'
    },

    getStatusColor(ascent) {
      if (ascent.outcome === 'summited') {
        return 'success'
      }

      if (ascent.outcome === 'unsuccessful') {
        return 'error'
      }

      if (ascent.outcome === 'cancelled') {
        return 'grey'
      }

      return 'warning'
    }
  }
}
</script>

<style scoped>
.reports-table :deep(th) {
  font-size: 16px;
  font-weight: 600;
  padding: 18px 20px;
}

.reports-table :deep(td) {
  font-size: 16px;
  padding: 18px 20px;
  vertical-align: middle;
}

.reports-table :deep(.v-chip) {
  font-size: 14px;
}

.v-card-title {
  white-space: normal;
}
</style>