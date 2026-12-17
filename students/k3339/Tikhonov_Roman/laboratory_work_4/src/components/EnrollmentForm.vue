<template>
  <v-card>
    <v-card-title>{{ item ? 'Редактирование записи' : 'Новая запись на курс' }}</v-card-title>
    <v-card-text>
      <v-form @submit.prevent="save">
        <v-select v-model="form.applicant" :items="applicantOptions" item-title="title" item-value="id" label="Соискатель" required />
        <v-select v-model="form.course" :items="courses" item-title="name" item-value="id" label="Курс" required />
        <v-text-field v-model="form.completion_date" label="Дата завершения (если завершён)" type="date" />
        <v-text-field v-model="form.resulting_rank" label="Полученный разряд (при завершении)" type="number" />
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
import enrollmentsApi from '@/api/enrollments'
import { errorMessages } from '@/utils/errors'
import { fullNameOf } from '@/utils/lookup'

export default {
  name: 'EnrollmentForm',
  props: {
    item: {
      type: Object,
      default: null
    },
    courses: {
      type: Array,
      required: true
    },
    applicants: {
      type: Array,
      required: true
    }
  },
  emits: ['saved', 'cancel'],
  data() {
    return {
      form: { applicant: null, course: null, completion_date: '', resulting_rank: '' },
      errors: [],
      saving: false
    }
  },
  computed: {
    applicantOptions() {
      return this.applicants.map((applicant) => ({
        id: applicant.id,
        title: fullNameOf(applicant)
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
              course: value.course,
              completion_date: value.completion_date || '',
              resulting_rank: value.resulting_rank === null ? '' : String(value.resulting_rank)
            }
          : { applicant: null, course: null, completion_date: '', resulting_rank: '' }
        this.errors = []
      }
    }
  },
  methods: {
    async save() {
      if (this.saving) return
      if (!this.form.applicant || !this.form.course) {
        this.errors = ['Выберите соискателя и курс']
        return
      }
      if (this.form.completion_date && this.form.resulting_rank === '') {
        this.errors = ['При завершении курса укажите полученный разряд']
        return
      }
      this.saving = true
      this.errors = []
      const data = {
        applicant: this.form.applicant,
        course: this.form.course,
        completion_date: this.form.completion_date || null,
        resulting_rank: this.form.resulting_rank === '' ? null : Number(this.form.resulting_rank)
      }
      try {
        if (this.item) {
          await enrollmentsApi.update(this.item.id, data)
        } else {
          await enrollmentsApi.create(data)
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
