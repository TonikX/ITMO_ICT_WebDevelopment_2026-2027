<template>
  <v-container>
    <v-btn variant="text" class="mb-2" @click="$router.push('/employers')">К работодателям</v-btn>
    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
    <h1 class="mb-2">{{ employer.name }}</h1>
    <v-card class="mb-6" max-width="560">
      <v-card-text>
        <div><strong>Адрес:</strong> {{ employer.address }}</div>
        <div><strong>Контактное лицо:</strong> {{ employer.contact_person }}</div>
        <div><strong>Телефон:</strong> {{ employer.phone }}</div>
        <div><strong>Email:</strong> {{ employer.email }}</div>
        <div><strong>ИНН:</strong> {{ employer.inn }}</div>
      </v-card-text>
    </v-card>
    <h2 class="mb-2">Вакансии ({{ employer.vacancies.length }})</h2>
    <v-table v-if="employer.vacancies.length">
      <thead>
        <tr>
          <th>Профессия</th>
          <th>Образование</th>
          <th>Зарплата</th>
          <th>Статус</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="vacancy in employer.vacancies" :key="vacancy.id">
          <td>{{ nameById(professions, vacancy.profession) }}</td>
          <td>{{ nameById(educations, vacancy.education, 'level') }}</td>
          <td>{{ vacancy.salary_min }} - {{ vacancy.salary_max }}</td>
          <td>{{ vacancy.status === 'open' ? 'открыта' : 'закрыта' }}</td>
        </tr>
      </tbody>
    </v-table>
    <p v-else class="mt-2">У работодателя нет вакансий</p>
  </v-container>
</template>

<script>
import employersApi from '@/api/employers'
import professionsApi from '@/api/professions'
import educationsApi from '@/api/educations'
import { errorMessages } from '@/utils/errors'
import { nameById } from '@/utils/lookup'

export default {
  data() {
    return {
      employer: { vacancies: [] },
      professions: [],
      educations: [],
      error: ''
    }
  },
  mounted() {
    this.load()
  },
  methods: {
    nameById,
    async load() {
      this.error = ''
      try {
        const [employer, professions, educations] = await Promise.all([
          employersApi.get(this.$route.params.id),
          professionsApi.list(),
          educationsApi.list()
        ])
        this.employer = employer.data
        this.professions = professions.data
        this.educations = educations.data
      } catch (e) {
        this.error = errorMessages(e)[0]
      }
    }
  }
}
</script>
