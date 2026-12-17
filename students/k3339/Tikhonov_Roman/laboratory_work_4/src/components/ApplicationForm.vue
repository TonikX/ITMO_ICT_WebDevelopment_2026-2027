<template>
  <v-card>
    <v-card-title>{{ item ? 'Редактирование заявки' : 'Новая заявка' }}</v-card-title>
    <v-card-text>
      <v-form @submit.prevent="save">
        <v-select v-model="form.applicant" :items="applicantOptions" item-title="title" item-value="id" label="Соискатель" required />
        <v-select v-model="form.vacancy" :items="vacancyOptions" item-title="title" item-value="id" label="Вакансия" required />
        <v-text-field v-model="form.offer_date" label="Дата предложения" required type="date" />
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
import applicationsApi from '@/api/applications'
import { errorMessages } from '@/utils/errors'
import { fullNameOf, nameById } from '@/utils/lookup'

export default {
  name: 'ApplicationForm',
  props: {
    item: {
      type: Object,
      default: null
    },
    applicants: {
      type: Array,
      required: true
    },
    vacancies: {
      type: Array,
      required: true
    },
    professions: {
      type: Array,
      required: true
    },
    employers: {
      type: Array,
      required: true
    }
  },
  emits: ['saved', 'cancel'],
  data() {
    return { form: { applicant: null, vacancy: null, offer_date: '' }, errors: [], saving: false }
  },
  computed: {
    applicantOptions() {
      return this.applicants.map((applicant) => ({
        id: applicant.id,
        title: fullNameOf(applicant)
      }))
    },
    vacancyOptions() {
      const options = this.vacancies.filter((vacancy) => vacancy.status === 'open')
      if (this.item && !options.some((vacancy) => vacancy.id === this.item.vacancy)) {
        const current = this.vacancies.find((vacancy) => vacancy.id === this.item.vacancy)
        if (current) {
          options.push(current)
        }
      }
      return options.map((vacancy) => ({
        id: vacancy.id,
        title: nameById(this.professions, vacancy.profession) + ' (' + nameById(this.employers, vacancy.employer) + ')'
      }))
    }
  },
  watch: {
    item: {
      immediate: true,
      handler(value) {
        this.form = value
          ? {
              applicant: value.applicant,
              vacancy: value.vacancy,
              offer_date: value.offer_date || ''
            }
          : {
              applicant: null,
              vacancy: null,
              offer_date: new Date().toISOString().slice(0, 10)
            }
        this.errors = []
      }
    }
  },
  methods: {
    async save() {
      if (this.saving) return
      if (!this.form.applicant || !this.form.vacancy || !this.form.offer_date) {
        this.errors = ['Выберите соискателя и вакансию, укажите дату']
        return
      }
      this.saving = true
      this.errors = []
      const data = {
        applicant: this.form.applicant,
        vacancy: this.form.vacancy,
        offer_date: this.form.offer_date
      }
      try {
        if (this.item) {
          await applicationsApi.update(this.item.id, data)
        } else {
          await applicationsApi.create(data)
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
