<template>
  <div>
    <h1 class="mb-4">Группы</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="mb-6">
      <v-card-title>Список групп</v-card-title>

      <v-table>
        <thead>
          <tr>
            <th>Название группы</th>
            <th>Клуб-организатор</th>
            <th>Количество участников</th>
            <th>Состав группы</th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="team in teams" :key="team.id">
            <td>{{ team.name }}</td>
            <td>{{ getClubName(team.organizer) }}</td>
            <td>{{ team.memberships.length }}</td>

            <td>
              <v-btn
                color="primary"
                variant="text"
                @click="selectedTeamId = team.id"
              >
                Участники
              </v-btn>
            </td>

            <td>
              <v-btn
                icon="mdi-pencil"
                color="primary"
                variant="text"
                size="small"
                title="Редактировать"
                @click="editTeam(team)"
              />

              <v-btn
                icon="mdi-delete"
                color="error"
                variant="text"
                size="small"
                title="Удалить"
                @click="confirmDelete(team)"
              />
            </td>
          </tr>

          <tr v-if="teams.length === 0">
            <td colspan="5" class="text-center">
              Группы отсутствуют
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-card class="mb-6">
      <v-card-title>
        {{ editingId ? 'Редактирование группы' : 'Создание группы' }}
      </v-card-title>

      <v-card-text>
        <v-form @submit.prevent="saveTeam">
          <v-text-field
            v-model="form.name"
            label="Название группы"
            required
          />

          <v-select
            v-model="form.organizer"
            :items="clubs"
            item-title="name"
            item-value="id"
            label="Клуб-организатор"
            required
          />

          <v-btn type="submit" color="primary">
            {{ editingId ? 'Сохранить изменения' : 'Создать' }}
          </v-btn>

          <v-btn
            v-if="editingId"
            variant="outlined"
            class="ml-3"
            @click="clearForm"
          >
            Отмена
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>

    <TeamMembers
      v-if="selectedTeam"
      :key="selectedTeam.id"
      :team="selectedTeam"
      @updated="loadTeams"
      @close="selectedTeamId = null"
    />

    <v-dialog v-model="dialog" max-width="450">
      <v-card>
        <v-card-title>Удаление группы</v-card-title>

        <v-card-text>
          Вы действительно хотите удалить группу
          «{{ teamToDelete?.name }}»?
        </v-card-text>

        <v-card-actions>
          <v-spacer />

          <v-btn @click="dialog = false">
            Отмена
          </v-btn>

          <v-btn color="error" @click="deleteTeam">
            Удалить
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api from '../api'
import TeamMembers from '../components/TeamMembers.vue'

export default {
  name: 'Teams',

  components: {
    TeamMembers
  },

  data() {
    return {
      teams: [],
      clubs: [],
      selectedTeamId: null,
      editingId: null,
      teamToDelete: null,
      dialog: false,
      error: '',

      form: {
        name: '',
        organizer: null
      }
    }
  },

  computed: {
    selectedTeam() {
      return this.teams.find(
        team => team.id === this.selectedTeamId
      )
    }
  },

  mounted() {
    this.loadTeams()
    this.loadClubs()
  },

  methods: {
    async loadTeams() {
      try {
        const response = await api.get('api/teams/')
        this.teams = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить список групп'
      }
    },

    async loadClubs() {
      try {
        const response = await api.get('api/clubs/')
        this.clubs = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить список клубов'
      }
    },

    getClubName(id) {
      const club = this.clubs.find(item => item.id === id)
      return club ? club.name : ''
    },

    editTeam(team) {
      this.error = ''
      this.editingId = team.id

      this.form = {
        name: team.name,
        organizer: team.organizer
      }
    },

    clearForm() {
      this.editingId = null
      this.error = ''

      this.form = {
        name: '',
        organizer: null
      }
    },

    async saveTeam() {
      this.error = ''

      if (!this.form.name.trim() || !this.form.organizer) {
        this.error = 'Заполните все поля'
        return
      }

      try {
        if (this.editingId) {
          await api.put(
            `api/teams/${this.editingId}/`,
            this.form
          )
        } else {
          await api.post('api/teams/', this.form)
        }

        this.clearForm()
        await this.loadTeams()
      } catch (error) {
        this.error = 'Не удалось сохранить группу'
      }
    },

    confirmDelete(team) {
      this.teamToDelete = team
      this.dialog = true
    },

    async deleteTeam() {
      this.error = ''

      try {
        const id = this.teamToDelete.id

        await api.delete(`api/teams/${id}/`)

        if (this.editingId === id) {
          this.clearForm()
        }

        if (this.selectedTeamId === id) {
          this.selectedTeamId = null
        }

        await this.loadTeams()
      } catch (error) {
        this.error = error.response?.data?.detail ||
          'Не удалось удалить группу'
      } finally {
        this.dialog = false
        this.teamToDelete = null
      }
    }
  }
}
</script>