<template>
  <div>
    <div class="d-flex align-center mb-4">
      <h1 class="text-h5">Исполнители</h1>
      <v-spacer />
      <v-btn color="primary" @click="openCreate">Добавить исполнителя</v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-checkbox v-model="activeOnly" label="Только активные" hide-details class="mb-2" />

    <v-table>
      <thead>
        <tr>
          <th>ФИО</th>
          <th>Должность</th>
          <th>Телефон</th>
          <th>E-mail</th>
          <th>Активен</th>
          <th />
        </tr>
      </thead>
      <tbody>
        <tr v-for="executor in filtered" :key="executor.id">
          <td>{{ executor.full_name }}</td>
          <td>{{ executor.position }}</td>
          <td>{{ executor.phone }}</td>
          <td>{{ executor.email }}</td>
          <td>{{ executor.is_active ? 'Да' : 'Нет' }}</td>
          <td class="text-right">
            <v-btn size="small" variant="text" @click="openEdit(executor)">Изменить</v-btn>
            <v-btn
              size="small"
              variant="text"
              :color="executor.is_active ? 'error' : 'success'"
              @click="toggleActive(executor)"
            >
              {{ executor.is_active ? 'Деактивировать' : 'Активировать' }}
            </v-btn>
          </td>
        </tr>
        <tr v-if="!filtered.length">
          <td colspan="6" class="text-center text-medium-emphasis py-4">Исполнителей нет</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="dialog" max-width="560">
      <v-card>
        <v-card-title>{{ editing ? 'Изменение исполнителя' : 'Новый исполнитель' }}</v-card-title>
        <v-card-text>
          <v-text-field v-model="form.last_name" label="Фамилия" />
          <v-text-field v-model="form.first_name" label="Имя" />
          <v-text-field v-model="form.patronymic" label="Отчество" />
          <v-text-field v-model="form.position" label="Должность" />
          <v-text-field v-model="form.phone" label="Телефон" />
          <v-text-field v-model="form.email" label="E-mail" type="email" />
          <v-checkbox v-model="form.is_active" label="Активен" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="save">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api, { getAll } from '@/api'
import { errorText } from '@/format'

export default {
  name: 'ExecutorListView',
  data() {
    return {
      executors: [],
      activeOnly: false,
      error: '',
      dialog: false,
      editing: null,
      form: {},
      saving: false,
    }
  },
  computed: {
    filtered() {
      return this.executors.filter((executor) => !this.activeOnly || executor.is_active)
    },
  },
  async mounted() {
    await this.load()
  },
  methods: {
    async load() {
      try {
        this.executors = await getAll('/api/executors/')
      } catch (error) {
        this.error = errorText(error)
      }
    },
    openCreate() {
      this.editing = null
      this.form = {
        last_name: '',
        first_name: '',
        patronymic: '',
        position: '',
        phone: '',
        email: '',
        is_active: true,
      }
      this.dialog = true
    },
    openEdit(executor) {
      this.editing = executor
      this.form = {
        last_name: executor.last_name,
        first_name: executor.first_name,
        patronymic: executor.patronymic,
        position: executor.position,
        phone: executor.phone,
        email: executor.email,
        is_active: executor.is_active,
      }
      this.dialog = true
    },
    async save() {
      this.saving = true
      this.error = ''
      try {
        if (this.editing) {
          await api.patch(`/api/executors/${this.editing.id}/`, this.form)
        } else {
          await api.post('/api/executors/', this.form)
        }
        this.dialog = false
        await this.load()
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.saving = false
      }
    },
    async toggleActive(executor) {
      this.error = ''
      try {
        await api.patch(`/api/executors/${executor.id}/`, { is_active: !executor.is_active })
        await this.load()
      } catch (error) {
        this.error = errorText(error)
      }
    },
  },
}
</script>
