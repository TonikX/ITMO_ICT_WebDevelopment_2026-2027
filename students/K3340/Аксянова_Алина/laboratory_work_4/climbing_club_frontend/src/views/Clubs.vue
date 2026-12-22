<template>
  <div>
    <h1 class="mb-4">Альпинистские клубы</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="mb-6">
      <v-card-title>Список клубов</v-card-title>

      <v-table>
        <thead>
          <tr>
            <th>Название</th>
            <th>Страна</th>
            <th>Город</th>
            <th>Контактное лицо</th>
            <th>Электронная почта</th>
            <th>Телефон</th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="club in clubs" :key="club.id">
            <td>{{ club.name }}</td>
            <td>{{ club.country }}</td>
            <td>{{ club.city }}</td>
            <td>{{ club.contact_name }}</td>
            <td>{{ club.email }}</td>
            <td>{{ club.phone }}</td>

            <td>
              <v-btn
                icon="mdi-pencil"
                color="primary"
                variant="text"
                size="small"
                title="Редактировать"
                @click="editClub(club)"
              />

              <v-btn
                icon="mdi-delete"
                color="error"
                variant="text"
                size="small"
                title="Удалить"
                @click="confirmDelete(club)"
              />
            </td>
          </tr>

          <tr v-if="clubs.length === 0">
            <td colspan="7" class="text-center">
              Клубы отсутствуют
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-card>
      <v-card-title>
        {{ editingId ? 'Редактирование клуба' : 'Добавление клуба' }}
      </v-card-title>

      <v-card-text>
        <v-form @submit.prevent="saveClub">
          <v-text-field
            v-model="form.name"
            label="Название клуба"
            required
          />

          <v-row>
            <v-col cols="12" md="6">
              <v-text-field
                v-model="form.country"
                label="Страна"
                required
              />
            </v-col>

            <v-col cols="12" md="6">
              <v-text-field
                v-model="form.city"
                label="Город"
                required
              />
            </v-col>
          </v-row>

          <v-text-field
            v-model="form.contact_name"
            label="Контактное лицо"
            required
          />

          <v-row>
            <v-col cols="12" md="6">
              <v-text-field
                v-model="form.email"
                label="Электронная почта"
                type="email"
                required
              />
            </v-col>

            <v-col cols="12" md="6">
              <v-text-field
                v-model="form.phone"
                label="Телефон"
                type="tel"
                required
              />
            </v-col>
          </v-row>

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
        <v-card-title>Удаление клуба</v-card-title>

        <v-card-text>
          Вы действительно хотите удалить клуб
          «{{ clubToDelete?.name }}»?
        </v-card-text>

        <v-card-actions>
          <v-spacer />

          <v-btn @click="dialog = false">
            Отмена
          </v-btn>

          <v-btn color="error" @click="deleteClub">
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
  name: 'Clubs',

  data() {
    return {
      clubs: [],
      editingId: null,
      clubToDelete: null,
      dialog: false,
      error: '',

      form: {
        name: '',
        country: '',
        city: '',
        contact_name: '',
        email: '',
        phone: ''
      }
    }
  },

  mounted() {
    this.loadClubs()
  },

  methods: {
    async loadClubs() {
      try {
        const response = await api.get('api/clubs/')
        this.clubs = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить список клубов'
      }
    },

    editClub(club) {
      this.error = ''
      this.editingId = club.id

      this.form = {
        name: club.name,
        country: club.country,
        city: club.city,
        contact_name: club.contact_name,
        email: club.email,
        phone: club.phone
      }
    },

    clearForm() {
      this.editingId = null
      this.error = ''

      this.form = {
        name: '',
        country: '',
        city: '',
        contact_name: '',
        email: '',
        phone: ''
      }
    },

    async saveClub() {
      this.error = ''

      if (Object.values(this.form).some(value => !value.trim())) {
        this.error = 'Заполните все поля'
        return
      }

      try {
        if (this.editingId) {
          await api.put(
            `api/clubs/${this.editingId}/`,
            this.form
          )
        } else {
          await api.post('api/clubs/', this.form)
        }

        this.clearForm()
        await this.loadClubs()
      } catch (error) {
        if (error.response?.data?.email) {
          this.error = 'Введите корректную электронную почту'
        } else {
          this.error = 'Не удалось сохранить данные клуба'
        }
      }
    },

    confirmDelete(club) {
      this.clubToDelete = club
      this.dialog = true
    },

    async deleteClub() {
      this.error = ''

      try {
        const id = this.clubToDelete.id

        await api.delete(`api/clubs/${id}/`)

        if (this.editingId === id) {
          this.clearForm()
        }

        await this.loadClubs()
      } catch (error) {
        this.error = error.response?.data?.detail ||
          'Не удалось удалить клуб'
      } finally {
        this.dialog = false
        this.clubToDelete = null
      }
    }
  }
}
</script>