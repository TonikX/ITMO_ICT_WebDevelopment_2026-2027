<template>
  <v-container class="py-8">
    <v-alert v-if="errorMessage" type="error" class="mb-4">
      {{ errorMessage }}
    </v-alert>
    <v-alert v-if="successMessage" type="success" class="mb-4">
      {{ successMessage }}
    </v-alert>

    <v-form @submit.prevent="submit">
      <v-row>
        <v-col v-if="!isEditing" cols="12" md="6">
          <v-text-field
            v-model="form.user"
            label="ID учетной записи"
            type="number"
            min="1"
            required
          ></v-text-field>
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field v-model="form.surname" label="Фамилия" required></v-text-field>
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field v-model="form.name" label="Имя" required></v-text-field>
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field v-model="form.patronymic" label="Отчество"></v-text-field>
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field v-model="form.phone" label="Телефонный номер" required></v-text-field>
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field v-model="form.birth_date" label="Дата рождения" type="date" required></v-text-field>
        </v-col>
        <v-col cols="12" md="6">
          <v-select
            v-model="form.driver_class"
            :items="driverClasses"
            item-title="name"
            item-value="id"
            label="Класс водителя"
            required
          ></v-select>
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field v-model="form.passport_series" label="Серия паспорта" required></v-text-field>
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field v-model="form.passport_number" label="Номер паспорта" required></v-text-field>
        </v-col>
        <v-col cols="12">
          <v-text-field
            v-model="form.passport_issued_by"
            label="Кем выдан паспорт"
            required
          ></v-text-field>
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field
            v-model="form.passport_issue_date"
            label="Дата выдачи паспорта"
            type="date"
            required
          ></v-text-field>
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field v-model="form.hire_date" label="Дата приема на работу" type="date" required></v-text-field>
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field
            v-model="form.salary"
            label="Зарплата"
            type="number"
            min="0"
            step="0.01"
            required
          ></v-text-field>
        </v-col>
      </v-row>

      <v-btn type="submit" color="primary" :loading="saving">
        {{ isEditing ? 'Сохранить изменения' : 'Создать водителя' }}
      </v-btn>
    </v-form>
  </v-container>
</template>

<script>
import api from '@/api'

const emptyForm = () => ({
  user: '',
  surname: '',
  name: '',
  patronymic: '',
  phone: '',
  birth_date: '',
  passport_series: '',
  passport_number: '',
  passport_issued_by: '',
  passport_issue_date: '',
  hire_date: '',
  salary: '',
  driver_class: null,
})

const editableFields = [
  'surname',
  'name',
  'patronymic',
  'phone',
  'birth_date',
  'passport_series',
  'passport_number',
  'passport_issued_by',
  'passport_issue_date',
  'hire_date',
  'salary',
  'driver_class',
]

export default {
  name: 'DriverForm',
  props: {
    driver: {
      type: Object,
      default: null,
    },
  },
  emits: ['saved'],
  data() {
    return {
      form: emptyForm(),
      driverClasses: [],
      saving: false,
      errorMessage: '',
      successMessage: '',
    }
  },
  computed: {
    isEditing() {
      return Boolean(this.driver?.id)
    },
  },
  watch: {
    driver: {
      immediate: true,
      handler(driver) {
        this.form = { ...emptyForm(), ...(driver || {}) }
      },
    },
  },
  methods: {
    async fetchDriverClasses() {
      try {
        const response = await api.get('/api/driver-classes/')
        this.driverClasses = response.data
      } catch (error) {
        this.errorMessage = this.formatError(error, 'Не удалось загрузить классы водителей.')
      }
    },
    formatError(error, fallback) {
      const data = error.response?.data
      if (!data) return fallback
      if (typeof data === 'string') return data
      return Object.entries(data)
        .map(([field, messages]) => `${field}: ${Array.isArray(messages) ? messages.join(', ') : messages}`)
        .join('; ')
    },
    async submit() {
      if (this.saving) return

      this.saving = true
      this.errorMessage = ''
      this.successMessage = ''
      try {
        const payload = Object.fromEntries(
          editableFields.map((field) => [field, this.form[field]])
        )
        payload.driver_class = Number(payload.driver_class)

        let response
        if (this.isEditing) {
          response = await api.patch(`/api/drivers/${this.driver.id}/`, payload)
        } else {
          payload.user = Number(this.form.user)
          response = await api.post('/api/drivers/', payload)
          this.form = emptyForm()
        }

        this.successMessage = this.isEditing
          ? 'Данные водителя сохранены.'
          : 'Водитель создан.'
        this.$emit('saved', response.data)
      } catch (error) {
        this.errorMessage = this.formatError(
          error,
          this.isEditing ? 'Не удалось сохранить данные водителя.' : 'Не удалось создать водителя.'
        )
      } finally {
        this.saving = false
      }
    },
  },
  mounted() {
    this.fetchDriverClasses()
  },
}
</script>
