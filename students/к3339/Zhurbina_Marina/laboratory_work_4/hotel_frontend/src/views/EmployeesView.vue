<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="text-h5">Служащие</h1>
      <v-spacer />
      <v-btn color="primary" @click="openCreate">Принять на работу</v-btn>
    </div>

    <v-alert v-if="error" type="error" :text="error" class="mb-4" />

    <v-table>
      <thead>
        <tr>
          <th>ФИО</th>
          <th>Дата приёма</th>
          <th>Дата увольнения</th>
          <th>Статус</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="employee in employees" :key="employee.id">
          <td>{{ fullName(employee) }}</td>
          <td>{{ formatDate(employee.hire_date) }}</td>
          <td>{{ formatDate(employee.fire_date) }}</td>
          <td>
            <v-chip
              :color="employee.fire_date ? 'red' : 'green'"
              size="small"
            >
              {{ employee.fire_date ? 'Уволен' : 'Работает' }}
            </v-chip>
          </td>
          <td>
            <v-btn icon="mdi-pencil" variant="text" size="small" @click="openEdit(employee)" />
            <v-btn
              v-if="!employee.fire_date"
              icon="mdi-account-remove"
              variant="text"
              size="small"
              @click="openFire(employee)"
            />
          </td>
        </tr>
        <tr v-if="!employees.length">
          <td colspan="5">Служащих нет</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="dialog" max-width="480">
      <v-card :title="editingId ? 'Личные данные служащего' : 'Приём на работу'">
        <v-card-text>
          <v-text-field v-model="form.last_name" label="Фамилия" />
          <v-text-field v-model="form.first_name" label="Имя" />
          <v-text-field v-model="form.middle_name" label="Отчество" />
          <v-text-field
            v-if="!editingId"
            v-model="form.hire_date"
            label="Дата приёма"
            type="date"
          />
          <v-alert v-if="formError" type="error" :text="formError" class="mt-2" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :disabled="saving" @click="save">
            {{ editingId ? 'Сохранить' : 'Принять' }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="fireDialog" max-width="420">
      <v-card title="Увольнение">
        <v-card-text>
          <p>{{ fireTarget ? fullName(fireTarget) : '' }}</p>
          <v-text-field v-model="fireDate" label="Дата увольнения" type="date" />
          <v-alert v-if="fireError" type="error" :text="fireError" class="mt-2" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="fireDialog = false">Отмена</v-btn>
          <v-btn color="error" :disabled="saving" @click="fire">Уволить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script>
import http from '@/api/http'
import { errorText } from '@/api/errors'

export default {
  name: 'EmployeesView',
  data() {
    return {
      employees: [],
      dialog: false,
      editingId: null,
      form: {},
      fireDialog: false,
      fireTarget: null,
      fireDate: '',
      error: '',
      formError: '',
      fireError: '',
      saving: false
    }
  },
  methods: {
    fullName(employee) {
      return [employee.last_name, employee.first_name, employee.middle_name]
        .filter(Boolean)
        .join(' ')
    },
    formatDate(value) {
      return value ? value.split('-').reverse().join('.') : '—'
    },
    todayIso() {
      const d = new Date()
      const mm = String(d.getMonth() + 1).padStart(2, '0')
      const dd = String(d.getDate()).padStart(2, '0')
      return `${d.getFullYear()}-${mm}-${dd}`
    },
    async fetchEmployees() {
      try {
        const response = await http.get('/api/employees/')
        this.employees = response.data
      } catch (e) {
        this.error = errorText(e)
      }
    },
    openCreate() {
      this.editingId = null
      this.form = {
        last_name: '',
        first_name: '',
        middle_name: '',
        hire_date: this.todayIso()
      }
      this.formError = ''
      this.dialog = true
    },
    openEdit(employee) {
      this.editingId = employee.id
      this.form = {
        last_name: employee.last_name,
        first_name: employee.first_name,
        middle_name: employee.middle_name
      }
      this.formError = ''
      this.dialog = true
    },
    openFire(employee) {
      this.fireTarget = employee
      this.fireDate = this.todayIso()
      this.fireError = ''
      this.fireDialog = true
    },
    async save() {
      if (this.saving) return
      this.saving = true
      this.formError = ''
      try {
        if (this.editingId) {
          await http.patch(`/api/employees/${this.editingId}/`, {
            last_name: this.form.last_name,
            first_name: this.form.first_name,
            middle_name: this.form.middle_name
          })
        } else {
          await http.post('/api/employees/', {
            last_name: this.form.last_name,
            first_name: this.form.first_name,
            middle_name: this.form.middle_name,
            hire_date: this.form.hire_date
          })
        }
        this.dialog = false
        await this.fetchEmployees()
      } catch (e) {
        this.formError = errorText(e)
      } finally {
        this.saving = false
      }
    },
    async fire() {
      if (this.saving || !this.fireTarget) return
      this.saving = true
      this.fireError = ''
      try {
        await http.patch(`/api/employees/${this.fireTarget.id}/`, {
          fire_date: this.fireDate
        })
        this.fireDialog = false
        await this.fetchEmployees()
      } catch (e) {
        this.fireError = errorText(e)
      } finally {
        this.saving = false
      }
    }
  },
  mounted() {
    this.fetchEmployees()
  }
}
</script>
