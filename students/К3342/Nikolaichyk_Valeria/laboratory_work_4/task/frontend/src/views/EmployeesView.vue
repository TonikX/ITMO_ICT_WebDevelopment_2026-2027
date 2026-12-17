<template>
  <v-container class="mt-5">

    <v-btn to="/home" variant="text" color="primary" class="mb-4">
      <v-icon start>mdi-arrow-left</v-icon>
      На главную
    </v-btn>

    <h1 class="mb-5">
      <v-icon color="primary">mdi-account-group</v-icon>
      Управление сотрудниками
    </h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-alert v-if="success" type="success" class="mb-4">
      {{ success }}
    </v-alert>

    <v-card elevation="3">

      <v-tabs v-model="tab" color="primary" show-arrows>
        <v-tab value="employees">Сотрудники</v-tab>
        <v-tab value="keepers">Смотрители</v-tab>
        <v-tab value="veterinarians">Ветеринары</v-tab>
      </v-tabs>

      <div class="pa-5">

        <v-text-field
            v-model="search"
            label="Поиск"
            prepend-inner-icon="mdi-magnify"
            variant="outlined"
            clearable
        />

        <v-btn color="primary" class="mb-5" @click="openForm()">
          <v-icon start>mdi-plus</v-icon>
          {{ tab === 'employees'
              ? 'Добавить сотрудника'
              : 'Назначить сотрудника' }}
        </v-btn>

        <v-data-table
            :headers="headers"
            :items="records[tab]"
            :search="search || ''"
            :loading="loading"
            no-data-text="Записи отсутствуют"
            items-per-page-text="Записей на странице"
        >

          <template #item.animal="{ item }">
            {{ getAnimalName(item.animal) }}
          </template>

          <template #item.employee="{ item }">
            {{ getEmployeeName(item.employee) }}
          </template>

          <template #item.actions="{ item }">

            <v-btn
                v-if="tab === 'employees'"
                icon="mdi-eye"
                color="primary"
                variant="text"
                @click="openDetails(item)"
            />

            <v-btn
                icon="mdi-pencil"
                color="primary"
                variant="text"
                @click="openForm(item)"
            />

            <v-btn
                icon="mdi-delete"
                color="error"
                variant="text"
                @click="removeItem(item)"
            />

          </template>

        </v-data-table>

      </div>

    </v-card>

    <!-- Форма добавления и редактирования -->

    <v-dialog v-model="dialog" max-width="600">

      <v-card class="pa-6">

        <h2 class="mb-5">
          {{ form.id ? 'Редактирование записи' : 'Добавление записи' }}
        </h2>

        <v-alert v-if="formError" type="error" class="mb-4">
          {{ formError }}
        </v-alert>

        <v-form @submit.prevent="saveItem">

          <template v-if="tab === 'employees'">

            <v-text-field
                v-model="form.personnel_number"
                label="Табельный номер"
                variant="outlined"
                required
            />

            <v-text-field
                v-model="form.full_name"
                label="ФИО"
                variant="outlined"
                required
            />

            <v-text-field
                v-model="form.birth_date"
                label="Дата рождения"
                type="date"
                variant="outlined"
                required
            />

            <v-text-field
                v-model="form.phone"
                label="Номер телефона"
                type="tel"
                variant="outlined"
                required
            />

            <v-text-field
                v-model="form.email"
                label="Электронная почта"
                type="email"
                variant="outlined"
            />

          </template>

          <template v-else>

            <v-select
                v-model="form.animal"
                :items="animals"
                item-title="name"
                item-value="id"
                label="Животное"
                variant="outlined"
                required
            />

            <v-select
                v-model="form.employee"
                :items="records.employees"
                item-title="full_name"
                item-value="id"
                label="Сотрудник"
                variant="outlined"
                required
            />

          </template>

          <v-btn
              color="primary"
              type="submit"
              class="mr-3"
              :loading="saving"
          >
            Сохранить
          </v-btn>

          <v-btn variant="outlined" @click="dialog = false">
            Отмена
          </v-btn>

        </v-form>

      </v-card>

    </v-dialog>

    <!-- Карточка сотрудника -->

    <v-dialog v-model="detailsDialog" max-width="650">

      <v-card v-if="selectedEmployee" class="pa-6">

        <v-icon color="primary" size="50">
          mdi-account-circle
        </v-icon>

        <h2 class="my-4">{{ selectedEmployee.full_name }}</h2>

        <p>Табельный номер: {{ selectedEmployee.personnel_number }}</p>
        <p>Дата рождения: {{ selectedEmployee.birth_date }}</p>
        <p>Телефон: {{ selectedEmployee.phone }}</p>
        <p>Почта: {{ selectedEmployee.email || 'Не указана' }}</p>

        <v-divider class="my-5"/>

        <h3>Животные под присмотром</h3>

        <v-list>
          <v-list-item
              v-for="item in employeeKeepers"
              :key="item.id"
              :title="getAnimalName(item.animal)"
              prepend-icon="mdi-paw"
              :to="`/animals/${item.animal}`"
          />
        </v-list>

        <p v-if="!employeeKeepers.length">
          Животные не назначены
        </p>

        <v-divider class="my-5"/>

        <h3>Ветеринарное обслуживание</h3>

        <v-list>
          <v-list-item
              v-for="item in employeeVeterinarians"
              :key="item.id"
              :title="getAnimalName(item.animal)"
              prepend-icon="mdi-medical-bag"
              :to="`/animals/${item.animal}`"
          />
        </v-list>

        <p v-if="!employeeVeterinarians.length">
          Животные не назначены
        </p>

        <v-btn
            color="primary"
            class="mt-5"
            @click="detailsDialog = false"
        >
          Закрыть
        </v-btn>

      </v-card>

    </v-dialog>

  </v-container>
</template>

<script>
import api from '../api'

export default {
  data() {
    return {
      tab: 'employees',
      search: '',

      records: {
        employees: [],
        keepers: [],
        veterinarians: []
      },

      animals: [],

      endpoints: {
        employees: '/api/employees/',
        keepers: '/api/animal-keepers/',
        veterinarians: '/api/veterinarian-assignments/'
      },

      dialog: false,
      detailsDialog: false,
      selectedEmployee: null,

      form: {},
      error: '',
      success: '',
      formError: '',
      loading: false,
      saving: false
    }
  },

  computed: {
    headers() {
      if (this.tab === 'employees') {
        return [
          { title: 'Табельный номер', key: 'personnel_number' },
          { title: 'ФИО', key: 'full_name' },
          { title: 'Дата рождения', key: 'birth_date' },
          { title: 'Телефон', key: 'phone' },
          { title: 'Электронная почта', key: 'email' },
          { title: 'Действия', key: 'actions', sortable: false }
        ]
      }

      return [
        { title: 'Номер', key: 'id' },
        { title: 'Животное', key: 'animal' },
        { title: 'Сотрудник', key: 'employee' },
        { title: 'Действия', key: 'actions', sortable: false }
      ]
    },

    employeeKeepers() {
      return this.records.keepers.filter(
          item => item.employee === this.selectedEmployee?.id
      )
    },

    employeeVeterinarians() {
      return this.records.veterinarians.filter(
          item => item.employee === this.selectedEmployee?.id
      )
    }
  },

  methods: {
    getAnimalName(id) {
      return this.animals.find(item => item.id === id)?.name || '—'
    },

    getEmployeeName(id) {
      return this.records.employees.find(
          item => item.id === id
      )?.full_name || '—'
    },

    async getList(url) {
      const response = await api.get(url)
      return response.data.results || response.data
    },

    async loadData() {
      this.loading = true
      this.error = ''

      try {
        const [employees, keepers, veterinarians, animals] =
            await Promise.all([
              this.getList(this.endpoints.employees),
              this.getList(this.endpoints.keepers),
              this.getList(this.endpoints.veterinarians),
              this.getList('/api/animals/')
            ])

        this.records.employees = employees
        this.records.keepers = keepers
        this.records.veterinarians = veterinarians
        this.animals = animals

      } catch (e) {
        this.error = 'Не удалось загрузить данные'
        console.error(e)
      } finally {
        this.loading = false
      }
    },

    openForm(item = null) {
      this.formError = ''

      if (item) {
        this.form = { ...item }

      } else if (this.tab === 'employees') {
        this.form = {
          personnel_number: '',
          full_name: '',
          birth_date: '',
          phone: '',
          email: ''
        }

      } else {
        this.form = {
          animal: null,
          employee: null
        }
      }

      this.dialog = true
    },

    openDetails(employee) {
      this.selectedEmployee = employee
      this.detailsDialog = true
    },

    async saveItem() {
      this.formError = ''
      this.success = ''

      const { id, ...data } = this.form

      if (this.tab !== 'employees') {
        const duplicate = this.records[this.tab].some(
            item => item.id !== id &&
                item.animal === data.animal &&
                item.employee === data.employee
        )

        if (duplicate) {
          this.formError = 'Сотрудник уже назначен этому животному'
          return
        }
      }

      this.saving = true

      try {
        const url = this.endpoints[this.tab]

        if (id) {
          await api.patch(`${url}${id}/`, data)
        } else {
          await api.post(url, data)
        }

        this.dialog = false
        this.success = 'Данные успешно сохранены'

        await this.loadData()

      } catch (e) {
        this.formError = e.response?.data
            ? JSON.stringify(e.response.data)
            : 'Ошибка сохранения данных'
      } finally {
        this.saving = false
      }
    },

    async removeItem(item) {
      if (!confirm('Удалить выбранную запись?')) {
        return
      }

      this.error = ''
      this.success = ''

      try {
        await api.delete(
            `${this.endpoints[this.tab]}${item.id}/`
        )

        this.success = 'Запись удалена'

        await this.loadData()

      } catch (e) {
        this.error = 'Не удалось удалить запись. Возможно, существуют связанные данные.'
      }
    }
  },

  watch: {
    tab() {
      this.search = ''
    }
  },

  mounted() {
    this.loadData()
  }
}
</script>