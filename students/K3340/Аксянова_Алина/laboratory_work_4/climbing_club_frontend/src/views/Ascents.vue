<template>
  <div>
    <h1 class="mb-4">Восхождения</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="mb-6">
      <v-card-title class="pa-5">
        Список восхождений
      </v-card-title>

      <v-table class="ascents-table">
        <thead>
          <tr>
            <th>Группа</th>
            <th>Маршрут</th>
            <th>Начало</th>
            <th>Окончание</th>
            <th class="text-center">Статус</th>
            <th class="text-center">Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="ascent in ascents" :key="ascent.id">
            <td>{{ getTeam(ascent.team)?.name }}</td>

            <td>{{ getRoute(ascent.route)?.name }}</td>

            <td>{{ formatDate(ascent.planned_start) }}</td>

            <td>{{ formatDate(ascent.planned_end) }}</td>

            <td class="text-center">
              <v-chip :color="getStatusColor(ascent)">
                {{ getStatus(ascent) }}
              </v-chip>
            </td>

            <td>
              <div class="action-buttons">
                <v-btn
                  color="primary"
                  variant="tonal"
                  @click="showDetails(ascent)"
                >
                  Подробнее
                </v-btn>

                <v-btn
                  v-if="!ascent.actual_start && !ascent.outcome"
                  color="success"
                  variant="tonal"
                  @click="openStart(ascent)"
                >
                  Начать
                </v-btn>

                <v-btn
                  v-if="ascent.actual_start && !ascent.actual_end && !ascent.outcome"
                  color="warning"
                  variant="tonal"
                  @click="openFinish(ascent)"
                >
                  Завершить
                </v-btn>
              </div>
            </td>
          </tr>

          <tr v-if="ascents.length === 0">
            <td colspan="6" class="text-center">
              Восхождения отсутствуют
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-card class="mb-6">
      <v-card-title class="pa-5">
        Планирование восхождения
      </v-card-title>

      <v-card-text>
        <v-form @submit.prevent="createAscent">
          <v-select
            v-model="form.route"
            :items="routeOptions"
            item-title="title"
            item-value="id"
            label="Маршрут"
            required
          />

          <v-select
            v-model="form.team"
            :items="availableTeams"
            item-title="name"
            item-value="id"
            label="Группа"
            no-data-text="Нет доступных групп"
            required
          />

          <v-row>
            <v-col cols="12" md="6">
              <v-text-field
                v-model="form.planned_start"
                label="Планируемое начало (МСК)"
                type="datetime-local"
                required
              />
            </v-col>

            <v-col cols="12" md="6">
              <v-text-field
                v-model="form.planned_end"
                label="Планируемое окончание (МСК)"
                type="datetime-local"
                required
              />
            </v-col>
          </v-row>

          <v-btn
            type="submit"
            color="primary"
            :loading="saving"
          >
            Запланировать восхождение
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>

    <v-dialog v-model="dialog" max-width="650">
      <v-card v-if="selectedAscent">
        <v-card-title class="pa-5">
          Информация о восхождении
        </v-card-title>

        <v-card-text>
          <p class="mb-2">
            <strong>Гора:</strong>
            {{ getMountainName(selectedRoute?.mountain) }}
          </p>

          <p class="mb-2">
            <strong>Маршрут:</strong>
            {{ selectedRoute?.name }}
          </p>

          <p class="mb-2">
            <strong>Описание маршрута:</strong>
            {{ selectedRoute?.description }}
          </p>

          <p class="mb-2">
            <strong>Группа:</strong>
            {{ selectedTeam?.name }}
          </p>

          <p class="mb-2">
            <strong>Планируемое начало:</strong>
            {{ formatDate(selectedAscent.planned_start) }}
          </p>

          <p class="mb-2">
            <strong>Планируемое окончание:</strong>
            {{ formatDate(selectedAscent.planned_end) }}
          </p>

          <p class="mb-2">
            <strong>Плановая продолжительность:</strong>
            {{ getDuration(selectedAscent) }}
          </p>

          <p v-if="selectedAscent.actual_start" class="mb-2">
            <strong>Фактическое начало:</strong>
            {{ formatDate(selectedAscent.actual_start) }}
          </p>

          <p v-if="selectedAscent.actual_end" class="mb-2">
            <strong>Фактическое окончание:</strong>
            {{ formatDate(selectedAscent.actual_end) }}
          </p>

          <p class="mb-2">
            <strong>Статус:</strong>
            {{ getStatus(selectedAscent) }}
          </p>

          <p v-if="selectedAscent.group_notes" class="mb-2">
            <strong>Комментарий о состоянии группы:</strong>
            {{ selectedAscent.group_notes }}
          </p>

          <v-divider class="my-4" />

          <h3 class="mb-3">Состав группы</h3>

          <v-table>
            <thead>
              <tr>
                <th>ФИО</th>
                <th>Статус участника</th>
              </tr>
            </thead>

            <tbody>
              <tr
                v-for="member in selectedTeam?.memberships"
                :key="member.id"
              >
                <td>{{ member.climber_name }}</td>
                <td>{{ getMemberStatus(member.outcome) }}</td>
              </tr>
            </tbody>
          </v-table>
        </v-card-text>

        <v-card-actions>
          <v-spacer />

          <v-btn color="primary" @click="dialog = false">
            Закрыть
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="startDialog" max-width="600">
      <AscentStart
        v-if="startDialog && selectedAscent && selectedTeam"
        :ascent="selectedAscent"
        :team="selectedTeam"
        @saved="onStartSaved"
        @close="startDialog = false"
      />
    </v-dialog>

    <v-dialog v-model="finishDialog" max-width="750">
      <AscentFinish
        v-if="finishDialog && selectedAscent && selectedTeam"
        :ascent="selectedAscent"
        :team="selectedTeam"
        @saved="onFinishSaved"
        @close="finishDialog = false"
      />
    </v-dialog>
  </div>
</template>

<script>
import api from '../api'
import AscentStart from '../components/AscentStart.vue'
import AscentFinish from '../components/AscentFinish.vue'

export default {
  name: 'Ascents',

  components: {
    AscentStart,
    AscentFinish
  },

  data() {
    return {
      ascents: [],
      routes: [],
      teams: [],
      mountains: [],
      selectedAscent: null,
      dialog: false,
      startDialog: false,
      finishDialog: false,
      saving: false,
      error: '',

      form: {
        route: null,
        team: null,
        planned_start: '',
        planned_end: ''
      }
    }
  },

  computed: {
    availableTeams() {
      const usedTeams = this.ascents.map(
        ascent => ascent.team
      )

      return this.teams.filter(
        team => !usedTeams.includes(team.id) &&
          team.memberships.length > 0
      )
    },

    routeOptions() {
      return this.routes.map(route => ({
        id: route.id,
        title: this.getMountainName(route.mountain) +
          ' - ' + route.name
      }))
    },

    selectedTeam() {
      return this.getTeam(this.selectedAscent?.team)
    },

    selectedRoute() {
      return this.getRoute(this.selectedAscent?.route)
    }
  },

  mounted() {
    this.loadData()
  },

  methods: {
    async loadData() {
      this.error = ''

      try {
        const [ascents, routes, teams, mountains] =
          await Promise.all([
            api.get('api/ascents/'),
            api.get('api/routes/'),
            api.get('api/teams/'),
            api.get('api/mountains/')
          ])

        this.ascents = ascents.data
        this.routes = routes.data
        this.teams = teams.data
        this.mountains = mountains.data
      } catch (error) {
        this.error = 'Не удалось загрузить данные'
      }
    },

    getTeam(id) {
      return this.teams.find(team => team.id === id)
    },

    getRoute(id) {
      return this.routes.find(route => route.id === id)
    },

    getMountainName(id) {
      const mountain = this.mountains.find(
        item => item.id === id
      )

      return mountain ? mountain.name : ''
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

    getDuration(ascent) {
      const start = new Date(ascent.planned_start)
      const end = new Date(ascent.planned_end)

      const minutes = Math.round((end - start) / 60000)

      const days = Math.floor(minutes / 1440)
      const hours = Math.floor((minutes % 1440) / 60)
      const remainingMinutes = minutes % 60

      return `${days} дн. ${hours} ч. ${remainingMinutes} мин.`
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

      if (ascent.actual_start) {
        return 'В процессе'
      }

      return 'Запланировано'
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

      if (ascent.actual_start) {
        return 'warning'
      }

      return 'primary'
    },

    getMemberStatus(outcome) {
      const statuses = {
        planned: 'Запланировано',
        started: 'Вышел',
        summited: 'Достиг вершины',
        unsuccessful: 'Не достиг вершины',
        absent: 'Не вышел'
      }

      return statuses[outcome] || outcome
    },

    showDetails(ascent) {
      this.selectedAscent = ascent
      this.dialog = true
    },

    openStart(ascent) {
      this.selectedAscent = ascent
      this.startDialog = true
    },

    async onStartSaved() {
      this.startDialog = false
      this.selectedAscent = null
      await this.loadData()
    },

    openFinish(ascent) {
      this.selectedAscent = ascent
      this.finishDialog = true
    },

    async onFinishSaved() {
      this.finishDialog = false
      this.selectedAscent = null
      await this.loadData()
    },

    async createAscent() {
      if (this.saving) return

      this.error = ''

      if (
        !this.form.route ||
        !this.form.team ||
        !this.form.planned_start ||
        !this.form.planned_end
      ) {
        this.error = 'Заполните все поля'
        return
      }

      if (this.form.planned_end <= this.form.planned_start) {
        this.error = 'Окончание должно быть позже начала'
        return
      }

      this.saving = true

      try {
        await api.post('api/ascents/', {
          route: this.form.route,
          team: this.form.team,
          planned_start: this.form.planned_start + '+03:00',
          planned_end: this.form.planned_end + '+03:00'
        })

        this.form = {
          route: null,
          team: null,
          planned_start: '',
          planned_end: ''
        }

        await this.loadData()
      } catch (error) {
        if (error.response?.data?.team) {
          this.error = 'Для этой группы уже создано восхождение'
        } else {
          this.error = 'Не удалось создать восхождение'
        }
      } finally {
        this.saving = false
      }
    }
  }
}
</script>

<style scoped>
.ascents-table :deep(th) {
  font-size: 16px;
  font-weight: 600;
  padding: 18px 20px;
}

.ascents-table :deep(td) {
  font-size: 16px;
  padding: 20px;
  vertical-align: middle;
}

.ascents-table :deep(.v-chip) {
  font-size: 14px;
}

.action-buttons {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.action-buttons .v-btn {
  width: 130px;
  font-size: 14px;
}
</style>