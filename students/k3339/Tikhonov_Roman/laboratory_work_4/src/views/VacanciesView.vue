<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="mr-4">Вакансии</h1>
      <v-btn color="primary" @click="openCreate">Добавить</v-btn>
    </div>
    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>

    <div class="d-flex align-center mb-4">
      <v-select v-model="filterProfession" :items="professions" item-title="name" item-value="id" label="Профессия" clearable class="mr-4" style="max-width: 220px" />
      <v-select v-model="filterEducation" :items="educations" item-title="level" item-value="id" label="Образование" clearable class="mr-4" style="max-width: 220px" />
      <v-select v-model="filterStatus" :items="statuses" item-title="title" item-value="value" label="Статус" clearable class="mr-4" style="max-width: 180px" />
      <v-text-field v-model="filterSalaryMin" label="Зарплата от" type="number" class="mr-4" style="max-width: 160px" />
      <v-text-field v-model="filterSalaryMax" label="Зарплата до" type="number" style="max-width: 160px" />
    </div>

    <vacancy-list :items="filteredItems" :employers="employers" :professions="professions" :educations="educations" @edit="openEdit" @remove="remove" />

    <v-card class="mt-6" max-width="560">
      <v-card-title class="text-wrap">Вакансии с высшим образованием и зарплатой в диапазоне</v-card-title>
      <v-card-text>
        <div class="d-flex align-center mb-2">
          <v-text-field v-model="queryMinSalary" label="От" type="number" class="mr-4" style="max-width: 140px" />
          <v-text-field v-model="queryMaxSalary" label="До" type="number" class="mr-4" style="max-width: 140px" />
          <v-btn color="primary" :loading="counting" @click="countVacancies">Подсчитать</v-btn>
        </div>
        <v-alert v-if="countError" type="error" class="mb-2">{{ countError }}</v-alert>
        <p v-if="vacanciesCount !== null">Найдено вакансий: {{ vacanciesCount }}</p>
      </v-card-text>
    </v-card>

    <v-dialog v-model="dialog" max-width="640">
      <vacancy-form :item="editing" :employers="employers" :professions="professions" :educations="educations" @saved="onSaved" @cancel="dialog = false" />
    </v-dialog>
  </v-container>
</template>

<script>
import VacancyForm from '@/components/VacancyForm.vue'
import VacancyList from '@/components/VacancyList.vue'
import vacanciesApi from '@/api/vacancies'
import employersApi from '@/api/employers'
import professionsApi from '@/api/professions'
import educationsApi from '@/api/educations'
import analyticsApi from '@/api/analytics'
import { errorMessages } from '@/utils/errors'

export default {
  components: { VacancyForm, VacancyList },
  data() {
    return {
      items: [],
      employers: [],
      professions: [],
      educations: [],
      error: '',
      dialog: false,
      editing: null,
      filterProfession: null,
      filterEducation: null,
      filterStatus: null,
      filterSalaryMin: '',
      filterSalaryMax: '',
      statuses: [
        { value: 'open', title: 'открыта' },
        { value: 'closed', title: 'закрыта' }
      ],
      queryMinSalary: '5000',
      queryMaxSalary: '60000',
      vacanciesCount: null,
      countError: '',
      counting: false
    }
  },
  computed: {
    filteredItems() {
      return this.items.filter((item) =>
        (!this.filterProfession || item.profession === this.filterProfession) &&
        (!this.filterEducation || item.education === this.filterEducation) &&
        (!this.filterStatus || item.status === this.filterStatus) &&
        (!this.filterSalaryMin || Number(item.salary_min) >= Number(this.filterSalaryMin)) &&
        (!this.filterSalaryMax || Number(item.salary_max) <= Number(this.filterSalaryMax))
      )
    }
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      this.error = ''
      try {
        const [vacancies, employers, professions, educations] = await Promise.all([
          vacanciesApi.list(),
          employersApi.list(),
          professionsApi.list(),
          educationsApi.list()
        ])
        this.items = vacancies.data
        this.employers = employers.data
        this.professions = professions.data
        this.educations = educations.data
      } catch (e) {
        this.error = 'Не удалось загрузить вакансии. Проверьте backend и CORS.'
      }
    },
    openCreate() {
      this.editing = null
      this.dialog = true
    },
    openEdit(item) {
      this.editing = item
      this.dialog = true
    },
    async remove(item) {
      this.error = ''
      try {
        await vacanciesApi.remove(item.id)
        await this.load()
      } catch (e) {
        this.error = 'Не удалось удалить вакансию.'
      }
    },
    onSaved() {
      this.dialog = false
      this.load()
    },
    async countVacancies() {
      if (this.counting) return
      this.counting = true
      this.countError = ''
      this.vacanciesCount = null
      try {
        const response = await analyticsApi.highEducationVacancies(
          Number(this.queryMinSalary),
          Number(this.queryMaxSalary)
        )
        this.vacanciesCount = response.data.vacancies_count
      } catch (e) {
        this.countError = errorMessages(e)[0]
      } finally {
        this.counting = false
      }
    }
  }
}
</script>
