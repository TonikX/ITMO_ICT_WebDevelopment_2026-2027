<template>
  <v-card>
    <v-card-title>{{ item ? 'Редактирование пособия' : 'Назначение пособия' }}</v-card-title>
    <v-card-text>
      <v-form @submit.prevent="save">
        <v-select v-model="form.applicant" :items="applicantOptions" item-title="title" item-value="id" label="Соискатель" required />
        <v-text-field v-model="form.allowance_no" label="Номер пособия" required type="number" />
        <v-text-field v-model="form.start_date" label="Дата начала" required type="date" />
        <v-text-field v-model="form.end_date" label="Дата окончания (если известна)" type="date" />
        <v-text-field v-model="form.amount" label="Сумма (пусто - 60% от последней зарплаты)" type="number" />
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
import allowancesApi from '@/api/allowances'
import { errorMessages } from '@/utils/errors'
import { fullNameOf } from '@/utils/lookup'

export default {
  name: 'AllowanceForm',
  props: {
    item: {
      type: Object,
      default: null
    },
    applicants: {
      type: Array,
      required: true
    }
  },
  emits: ['saved', 'cancel'],
  data() {
    return {
      form: { applicant: null, allowance_no: '', start_date: '', end_date: '', amount: '' },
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
              allowance_no: String(value.allowance_no),
              start_date: value.start_date,
              end_date: value.end_date || '',
              amount: String(Number(value.amount))
            }
          : { applicant: null, allowance_no: '', start_date: new Date().toISOString().slice(0, 10), end_date: '', amount: '' }
        this.errors = []
      }
    }
  },
  methods: {
    async save() {
      if (this.saving) return
      if (!this.form.applicant || this.form.allowance_no === '' || !this.form.start_date) {
        this.errors = ['Выберите соискателя, укажите номер и дату начала']
        return
      }
      this.saving = true
      this.errors = []
      const data = {
        applicant: this.form.applicant,
        allowance_no: Number(this.form.allowance_no),
        start_date: this.form.start_date,
        end_date: this.form.end_date || null
      }
      if (this.form.amount !== '') {
        data.amount = Number(this.form.amount)
      }
      try {
        if (this.item) {
          await allowancesApi.update(this.item.id, data)
        } else {
          await allowancesApi.create(data)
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
