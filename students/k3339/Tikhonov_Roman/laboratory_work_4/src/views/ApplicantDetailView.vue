<template>
  <v-container>
    <v-btn variant="text" class="mb-2" @click="$router.push('/applicants')">К соискателям</v-btn>
    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
    <h1 class="mb-2">{{ fullName }}</h1>
    <v-card class="mb-6" max-width="640">
      <v-card-text>
        <div><strong>Паспорт:</strong> {{ applicant.passport_number }}</div>
        <div><strong>Дата рождения:</strong> {{ applicant.date_of_birth }}</div>
        <div><strong>Адрес:</strong> {{ applicant.address }}</div>
        <div><strong>Телефон:</strong> {{ applicant.phone }}</div>
        <div><strong>Email:</strong> {{ applicant.email }}</div>
        <div><strong>Профессия:</strong> {{ nameById(professions, applicant.profession) }}</div>
        <div><strong>Образование:</strong> {{ nameById(educations, applicant.education, 'level') }}</div>
        <div><strong>Стаж:</strong> {{ applicant.experience_years }} лет</div>
        <div><strong>Разряд:</strong> {{ applicant.rank }}</div>
        <div><strong>Последняя зарплата:</strong> {{ applicant.last_salary }}</div>
      </v-card-text>
    </v-card>

    <h2 class="mb-2">Заявки ({{ applications.length }})</h2>
    <v-table v-if="applications.length">
      <thead>
        <tr>
          <th>Вакансия</th>
          <th>Дата предложения</th>
          <th>Статус</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in applications" :key="item.id">
          <td>{{ vacancyTitle(item.vacancy) }}</td>
          <td>{{ item.offer_date }}</td>
          <td>
            <v-chip :color="applicationColor(item.status)" size="small">{{ applicationText(item.status) }}</v-chip>
          </td>
        </tr>
      </tbody>
    </v-table>
    <p v-else class="mt-2">Заявок нет</p>

    <h2 class="mb-2 mt-6">Пособия ({{ allowances.length }})</h2>
    <v-table v-if="allowances.length">
      <thead>
        <tr>
          <th>Номер</th>
          <th>Период</th>
          <th>Сумма</th>
          <th>Статус</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in allowances" :key="item.id">
          <td>{{ item.allowance_no }}</td>
          <td>{{ item.start_date }} - {{ item.end_date || '...' }}</td>
          <td>{{ item.amount }}</td>
          <td>
            <v-chip :color="item.status === 'active' ? 'success' : 'grey'" size="small">{{ item.status === 'active' ? 'выплачивается' : 'прекращено' }}</v-chip>
          </td>
        </tr>
      </tbody>
    </v-table>
    <p v-else class="mt-2">Пособий нет</p>

    <h2 class="mb-2 mt-6">Курсы ({{ enrollments.length }})</h2>
    <v-table v-if="enrollments.length">
      <thead>
        <tr>
          <th>Курс</th>
          <th>Дата завершения</th>
          <th>Полученный разряд</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in enrollments" :key="item.id">
          <td>{{ nameById(courses, item.course) }}</td>
          <td>{{ item.completion_date || '-' }}</td>
          <td>{{ item.resulting_rank || '-' }}</td>
        </tr>
      </tbody>
    </v-table>
    <p v-else class="mt-2">Курсов нет</p>
  </v-container>
</template>

<script>
import applicantsApi from '@/api/applicants'
import professionsApi from '@/api/professions'
import educationsApi from '@/api/educations'
import vacanciesApi from '@/api/vacancies'
import employersApi from '@/api/employers'
import coursesApi from '@/api/courses'
import { errorMessages } from '@/utils/errors'
import { nameById, fullNameOf, vacancyTitleOf } from '@/utils/lookup'

export default {
  data() {
    return {
      applicant: {},
      professions: [],
      educations: [],
      vacancies: [],
      employers: [],
      courses: [],
      error: ''
    }
  },
  computed: {
    fullName() {
      return fullNameOf(this.applicant)
    },
    applications() {
      return this.applicant.applications || []
    },
    allowances() {
      return this.applicant.allowances || []
    },
    enrollments() {
      return this.applicant.enrollments || []
    }
  },
  mounted() {
    this.load()
  },
  methods: {
    nameById,
    applicationText(status) {
      const texts = { pending: 'на рассмотрении', accepted: 'принята', rejected: 'отклонена' }
      return texts[status] || status
    },
    applicationColor(status) {
      const colors = { pending: 'warning', accepted: 'success', rejected: 'grey' }
      return colors[status] || 'grey'
    },
    vacancyTitle(id) {
      const vacancy = this.vacancies.find((item) => item.id === id)
      if (!vacancy) {
        return id
      }
      return vacancyTitleOf(vacancy, this.professions, this.employers)
    },
    async load() {
      this.error = ''
      try {
        const [applicant, professions, educations, vacancies, employers, courses] = await Promise.all([
          applicantsApi.get(this.$route.params.id),
          professionsApi.list(),
          educationsApi.list(),
          vacanciesApi.list(),
          employersApi.list(),
          coursesApi.list()
        ])
        this.applicant = applicant.data
        this.professions = professions.data
        this.educations = educations.data
        this.vacancies = vacancies.data
        this.employers = employers.data
        this.courses = courses.data
      } catch (e) {
        this.error = errorMessages(e)[0]
      }
    }
  }
}
</script>
