<template>
  <v-card>
    <v-card-title>{{ item ? 'Редактирование резюме' : 'Новое резюме' }}</v-card-title>
    <v-card-text>
      <v-form @submit.prevent="save">
        <v-text-field v-model="form.last_name" label="Фамилия" required maxlength="64" />
        <v-text-field v-model="form.first_name" label="Имя" required maxlength="64" />
        <v-text-field v-model="form.middle_name" label="Отчество" maxlength="64" />
        <v-text-field v-model="form.passport_number" label="Номер паспорта" required maxlength="20" />
        <v-text-field v-model="form.date_of_birth" label="Дата рождения" required type="date" />
        <v-text-field v-model="form.address" label="Город прибытия и адрес" required maxlength="255" />
        <v-text-field v-model="form.phone" label="Телефон" required maxlength="20" />
        <v-text-field v-model="form.email" label="Электронная почта" maxlength="128" />
        <v-select v-model="form.profession" :items="professions" item-title="name" item-value="id" label="Профессия" required />
        <v-select v-model="form.education" :items="educations" item-title="level" item-value="id" label="Уровень образования" required />
        <v-text-field v-model="form.experience_years" label="Стаж (лет)" required type="number" />
        <v-text-field v-model="form.rank" label="Разряд" required type="number" />
        <v-text-field v-model="form.last_salary" label="Последняя зарплата" required type="number" />
        <v-alert v-for="message in errors" :key="message" type="error" class="mb-4">{{ message }}</v-alert>
      </v-form>
    </v-card-text>
    <v-card-actions>
      <v-spacer />
      <v-btn variant="text" @click="$emit('cancel')">Отмена</v-btn>
      <v-btn color="primary" :loading="saving" @click="save">Сохранить</v-btn>
    </v-card-actions>
  </v-card>
</template>

<script>
import applicantsApi from '@/api/applicants'
import { errorMessages } from '@/utils/errors'

export default {
  name: 'ApplicantForm',
  props: {
    item: {
      type: Object,
      default: null
    },
    professions: {
      type: Array,
      required: true
    },
    educations: {
      type: Array,
      required: true
    }
  },
  emits: ['saved', 'cancel'],
  data() {
    return {
      form: {
        last_name: '',
        first_name: '',
        middle_name: '',
        passport_number: '',
        date_of_birth: '',
        address: '',
        phone: '',
        email: '',
        profession: null,
        education: null,
        experience_years: '',
        rank: '',
        last_salary: ''
      },
      errors: [],
      saving: false
    }
  },
  watch: {
    item: {
      immediate: true,
      handler(value) {
        this.form = value
          ? {
              last_name: value.last_name,
              first_name: value.first_name,
              middle_name: value.middle_name || '',
              passport_number: value.passport_number,
              date_of_birth: value.date_of_birth,
              address: value.address,
              phone: value.phone,
              email: value.email || '',
              profession: value.profession,
              education: value.education,
              experience_years: String(value.experience_years),
              rank: String(value.rank),
              last_salary: String(value.last_salary)
            }
          : {
              last_name: '',
              first_name: '',
              middle_name: '',
              passport_number: '',
              date_of_birth: '',
              address: '',
              phone: '',
              email: '',
              profession: null,
              education: null,
              experience_years: '',
              rank: '',
              last_salary: ''
            }
        this.errors = []
      }
    }
  },
  methods: {
    async save() {
      if (this.saving) return
      const required = [
        'last_name', 'first_name', 'passport_number', 'date_of_birth',
        'address', 'phone', 'experience_years', 'rank', 'last_salary'
      ]
      if (required.some((field) => !this.form[field]) || !this.form.profession || !this.form.education) {
        this.errors = ['Заполните все обязательные поля']
        return
      }
      this.saving = true
      this.errors = []
      const data = {
        last_name: this.form.last_name,
        first_name: this.form.first_name,
        middle_name: this.form.middle_name,
        passport_number: this.form.passport_number,
        date_of_birth: this.form.date_of_birth,
        address: this.form.address,
        phone: this.form.phone,
        email: this.form.email,
        profession: this.form.profession,
        education: this.form.education,
        experience_years: Number(this.form.experience_years),
        rank: Number(this.form.rank),
        last_salary: Number(this.form.last_salary)
      }
      try {
        if (this.item) {
          await applicantsApi.update(this.item.id, data)
        } else {
          await applicantsApi.create(data)
        }
        this.$emit('saved')
      } catch (e) {
        this.errors = errorMessages(e)
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
