<template>
  <div>
    <h1 class="mb-4">Альпинисты</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="mb-6">
      <v-card-title>Список альпинистов</v-card-title>

      <v-table>
        <thead>
          <tr>
            <th>ФИО</th>
            <th>Клуб</th>
            <th>Адрес</th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="climber in climbers" :key="climber.id">
            <td>{{ climber.full_name }}</td>
            <td>{{ getClubName(climber.club) }}</td>
            <td>{{ climber.address }}</td>

            <td>
              <v-btn
                icon="mdi-pencil"
                color="primary"
                variant="text"
                size="small"
                title="Редактировать"
                @click="editClimber(climber)"
              />

              <v-btn
                icon="mdi-delete"
                color="error"
                variant="text"
                size="small"
                title="Удалить"
                @click="confirmDelete(climber)"
              />
            </td>
          </tr>

          <tr v-if="climbers.length === 0">
            <td colspan="4" class="text-center">
              Альпинисты отсутствуют
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-card>
      <v-card-title>
        {{ editingId
          ? 'Редактирование альпиниста'
          : 'Добавление альпиниста' }}
      </v-card-title>

      <v-card-text>
        <v-form @submit.prevent="saveClimber">
          <v-text-field
            v-model="form.full_name"
            label="ФИО"
            required
          />

          <v-select
            v-model="form.club"
            :items="clubs"
            item-title="name"
            item-value="id"
            label="Альпинистский клуб"
            required
          />

          <v-text-field
            v-model="form.address"
            label="Адрес"
            required
          />

          <v-btn type="submit" color="primary">
            {{ editingId ? 'Сохранить изменения' : 'Добавить' }}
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

    <v-dialog v-model="dialog" max-width="450">
      <v-card>
        <v-card-title>Удаление альпиниста</v-card-title>

        <v-card-text>
          Вы действительно хотите удалить альпиниста
          «{{ climberToDelete?.full_name }}»?
        </v-card-text>

        <v-card-actions>
          <v-spacer />

          <v-btn @click="dialog = false">
            Отмена
          </v-btn>

          <v-btn color="error" @click="deleteClimber">
            Удалить
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api from '../api'

export default {
  name: 'Climbers',

  data() {
    return {
      climbers: [],
      clubs: [],
      editingId: null,
      climberToDelete: null,
      dialog: false,
      error: '',

      form: {
        full_name: '',
        club: null,
        address: ''
      }
    }
  },

  mounted() {
    this.loadClimbers()
    this.loadClubs()
  },

  methods: {
    async loadClimbers() {
      try {
        const response = await api.get('api/climbers/')
        this.climbers = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить список альпинистов'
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

    editClimber(climber) {
      this.error = ''
      this.editingId = climber.id

      this.form = {
        full_name: climber.full_name,
        club: climber.club,
        address: climber.address
      }
    },

    clearForm() {
      this.editingId = null
      this.error = ''

      this.form = {
        full_name: '',
        club: null,
        address: ''
      }
    },

    async saveClimber() {
      this.error = ''

      if (
        !this.form.full_name.trim() ||
        !this.form.club ||
        !this.form.address.trim()
      ) {
        this.error = 'Заполните все поля'
        return
      }

      try {
        if (this.editingId) {
          await api.put(
            `api/climbers/${this.editingId}/`,
            this.form
          )
        } else {
          await api.post('api/climbers/', this.form)
        }

        this.clearForm()
        await this.loadClimbers()
      } catch (error) {
        this.error = 'Не удалось сохранить данные альпиниста'
      }
    },

    confirmDelete(climber) {
      this.climberToDelete = climber
      this.dialog = true
    },

    async deleteClimber() {
      this.error = ''

      try {
        const id = this.climberToDelete.id

        await api.delete(`api/climbers/${id}/`)

        if (this.editingId === id) {
          this.clearForm()
        }

        await this.loadClimbers()
      } catch (error) {
        this.error = error.response?.data?.detail ||
          'Не удалось удалить альпиниста'
      } finally {
        this.dialog = false
        this.climberToDelete = null
      }
    }
  }
}
</script>