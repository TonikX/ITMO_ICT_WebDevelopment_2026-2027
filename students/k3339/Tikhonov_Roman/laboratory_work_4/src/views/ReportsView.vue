<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="mr-4">Отчёты и аналитика</h1>
      <v-btn color="primary" :loading="loading" @click="load">Обновить</v-btn>
    </div>
    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
    <v-progress-linear v-if="loading" indeterminate class="mb-4" />

    <v-card class="mb-6">
      <v-card-title>Профессии соискателей, не представленные в вакансиях ({{ professionsNoVacancies.length }})</v-card-title>
      <v-card-text>
        <v-table v-if="professionsNoVacancies.length">
          <thead>
            <tr>
              <th>Профессия</th>
              <th>Описание</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in professionsNoVacancies" :key="item.id">
              <td>{{ item.name }}</td>
              <td>{{ item.description }}</td>
            </tr>
          </tbody>
        </v-table>
        <p v-else>Все профессии соискателей представлены в вакансиях</p>
      </v-card-text>
    </v-card>

    <v-card class="mb-6">
      <v-card-title>Подходящие вакансии для соискателей</v-card-title>
      <v-card-text>
        <div v-for="group in matching" :key="group.applicant.id" class="mb-4">
          <div class="font-weight-bold mb-1">{{ fullNameOf(group.applicant) }} - подходящих вакансий: {{ group.matching_vacancies.length }}</div>
          <v-table v-if="group.matching_vacancies.length">
            <thead>
              <tr>
                <th>Вакансия</th>
                <th>Зарплата</th>
                <th>Требуемый стаж</th>
                <th>Требуемый разряд</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="vacancy in group.matching_vacancies" :key="vacancy.id">
                <td>{{ vacancyTitle(vacancy) }}</td>
                <td>{{ vacancy.salary_min }} - {{ vacancy.salary_max }}</td>
                <td>{{ vacancy.required_experience }}</td>
                <td>{{ vacancy.required_rank }}</td>
              </tr>
            </tbody>
          </v-table>
          <p v-else class="mt-1">подходящих вакансий нет</p>
        </div>
        <p v-if="!matching.length">Нет данных по соискателям</p>
      </v-card-text>
    </v-card>

    <v-card>
      <v-card-title>Отчёт по предприятиям: открытые вакансии</v-card-title>
      <v-card-text>
        <div v-for="group in employerReport" :key="group.employer.id" class="mb-4">
          <div class="font-weight-bold mb-1">{{ group.employer.name }} - открытых вакансий: {{ group.open_vacancies_count }}</div>
          <v-table v-if="group.open_vacancies.length">
            <thead>
              <tr>
                <th>Профессия</th>
                <th>Зарплата</th>
                <th>Дата подачи</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="vacancy in group.open_vacancies" :key="vacancy.id">
                <td>{{ professionName(vacancy) }}</td>
                <td>{{ vacancy.salary_min }} - {{ vacancy.salary_max }}</td>
                <td>{{ vacancy.submission_date }}</td>
              </tr>
            </tbody>
          </v-table>
          <p v-else class="mt-1">открытых вакансий нет</p>
        </div>
        <p v-if="!employerReport.length">Нет данных по предприятиям</p>
      </v-card-text>
    </v-card>
  </v-container>
</template>

<script>
import analyticsApi from '@/api/analytics'
import applicantsApi from '@/api/applicants'
import employersApi from '@/api/employers'
import professionsApi from '@/api/professions'
import educationsApi from '@/api/educations'
import { errorMessages } from '@/utils/errors'
import { fullNameOf, vacancyTitleOf, nameById } from '@/utils/lookup'

export default {
  data() {
    return {
      loading: true,
      error: '',
      professionsNoVacancies: [],
      matching: [],
      employerReport: [],
      applicants: [],
      employers: [],
      professions: [],
      educations: []
    }
  },
  mounted() {
    this.load()
  },
  methods: {
    fullNameOf,
    vacancyTitle(vacancy) {
      return vacancyTitleOf(vacancy, this.professions, this.employers)
    },
    professionName(vacancy) {
      return nameById(this.professions, vacancy.profession)
    },
    async load() {
      this.loading = true
      this.error = ''
      try {
        const [noVacancies, matching, report, applicants, employers, professions, educations] = await Promise.all([
          analyticsApi.professionsWithoutVacancies(),
          analyticsApi.matchingVacancies(),
          analyticsApi.employersOpenVacancies(),
          applicantsApi.list(),
          employersApi.list(),
          professionsApi.list(),
          educationsApi.list()
        ])
        this.professionsNoVacancies = noVacancies.data
        this.matching = matching.data
        this.employerReport = report.data
        this.applicants = applicants.data
        this.employers = employers.data
        this.professions = professions.data
        this.educations = educations.data
      } catch (e) {
        this.error = errorMessages(e)[0]
      } finally {
        this.loading = false
      }
    }
  }
}
</script>
