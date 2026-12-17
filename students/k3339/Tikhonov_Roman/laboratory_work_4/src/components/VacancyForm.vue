<template>
  <v-card>
    <v-card-title>{{ item ? 'Редактирование вакансии' : 'Новая вакансия' }}</v-card-title>
    <v-card-text>
      <v-form @submit.prevent="save">
        <v-select v-model="form.employer" :items="employers" item-title="name" item-value="id" label="Работодатель" required />
        <v-select v-model="form.profession" :items="professions" item-title="name" item-value="id" label="Профессия" required />
        <v-select v-model="form.education" :items="educations" item-title="level" item-value="id" label="Уровень образования" required />
        <v-text-field v-model="form.required_experience" label="Требуемый стаж (лет)" required type="number" />
        <v-text-field v-model="form.required_rank" label="Требуемый разряд" required type="number" />
        <v-text-field v-model="form.salary_min" label="Зарплата от" required type="number" />
        <v-text-field v-model="form.salary_max" label="Зарплата до" required type="number" />
        <v-text-field v-model="form.submission_date" label="Дата подачи" required type="date" />
        <v-text-field v-model="form.description" label="Описание" maxlength="1000" />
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
import vacanciesApi from '@/api/vacancies'
import { errorMessages } from '@/utils/errors'

export default {
  name: 'VacancyForm',
  props: {
    item: {
      type: Object,
      default: null
    },
    employers: {
      type: Array,
      required: true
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
        employer: null,
        profession: null,
        education: null,
        required_experience: '',
        required_rank: '',
        salary_min: '',
        salary_max: '',
        submission_date: '',
        description: ''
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
              employer: value.employer,
              profession: value.profession,
              education: value.education,
              required_experience: String(value.required_experience),
              required_rank: String(value.required_rank),
              salary_min: String(Number(value.salary_min)),
              salary_max: String(Number(value.salary_max)),
              submission_date: value.submission_date,
              description: value.description || ''
            }
          : {
              employer: null,
              profession: null,
              education: null,
              required_experience: '',
              required_rank: '',
              salary_min: '',
              salary_max: '',
              submission_date: new Date().toISOString().slice(0, 10),
              description: ''
            }
        this.errors = []
      }
    }
  },
  methods: {
    async save() {
      if (this.saving) return
      if (!this.form.employer || !this.form.profession || !this.form.education) {
        this.errors = ['Выберите работодателя, профессию и уровень образования']
        return
      }
      if (!this.form.submission_date || this.form.salary_min === '' || this.form.salary_max === '') {
        this.errors = ['Заполните дату подачи и вилку зарплаты']
        return
      }
      this.saving = true
      this.errors = []
      const data = {
        employer: this.form.employer,
        profession: this.form.profession,
        education: this.form.education,
        required_experience: Number(this.form.required_experience),
        required_rank: Number(this.form.required_rank),
        salary_min: Number(this.form.salary_min),
        salary_max: Number(this.form.salary_max),
        submission_date: this.form.submission_date,
        description: this.form.description
      }
      try {
        if (this.item) {
          await vacanciesApi.update(this.item.id, data)
        } else {
          await vacanciesApi.create(data)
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
