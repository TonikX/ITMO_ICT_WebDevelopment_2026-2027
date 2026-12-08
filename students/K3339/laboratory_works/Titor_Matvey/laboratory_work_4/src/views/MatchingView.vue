<template>
  <h1 class="text-h4 mb-3">Подбор вакансий</h1>

  <v-row>
    <v-col cols="12" md="5">
      <v-card>
        <v-card-title>Соискатели</v-card-title>
        <v-card-text>
          <v-list density="compact">
            <v-list-item
              v-for="a in applicants" :key="a.id"
              :active="selected === a.id"
              @click="select(a)"
              :title="a.full_name"
              :subtitle="a.profession_name"
            />
          </v-list>
        </v-card-text>
      </v-card>
    </v-col>

    <v-col cols="12" md="7">
      <v-card v-if="selected">
        <v-card-title>Подходящие вакансии</v-card-title>
        <v-card-text>
          <v-alert v-if="!matches.length" type="info" density="compact">
            Подходящих вакансий не найдено
          </v-alert>
          <v-table v-else>
            <thead>
              <tr><th>Профессия</th><th>Работодатель</th><th>Зарплата</th><th>Подано</th><th></th></tr>
            </thead>
            <tbody>
              <tr v-for="v in matches" :key="v.id">
                <td>{{ v.profession_name }}</td>
                <td>{{ v.employer_name }}</td>
                <td>{{ v.salary }}</td>
                <td>{{ v.posted_at }}</td>
                <td>
                  <v-btn size="small" color="success" :disabled="suggested(v.id)" @click="suggest(v)">
                    {{ suggested(v.id) ? 'Уже предложена' : 'Предложить' }}
                  </v-btn>
                </td>
              </tr>
            </tbody>
          </v-table>

          <h3 class="text-h6 mt-5">Предложенные вакансии</h3>
          <v-table density="compact">
            <thead><tr><th>Вакансия</th><th>Дата</th><th>Принял</th></tr></thead>
            <tbody>
              <tr v-for="m in alreadySuggested" :key="m.id">
                <td>{{ m.vacancy_title }}</td>
                <td>{{ m.suggested_at }}</td>
                <td><v-icon :color="m.accepted ? 'success' : 'grey'">{{ m.accepted ? 'mdi-check' : 'mdi-minus' }}</v-icon></td>
              </tr>
              <tr v-if="!alreadySuggested.length"><td colspan="3" class="text-muted">Пока нет</td></tr>
            </tbody>
          </v-table>
        </v-card-text>
      </v-card>
      <v-alert v-else type="info">Выберите соискателя слева</v-alert>
    </v-col>
  </v-row>
</template>

<script>
import api from '../api'

export default {
  data() {
    return { applicants: [], selected: null, matches: [], suggestedList: [] }
  },
  computed: {
    alreadySuggested() {
      return this.suggestedList.filter((m) => m.applicant === this.selected)
    },
  },
  async mounted() {
    const r = await api.get('applicants/')
    this.applicants = r.data.results
    const m = await api.get('vacancy-matches/')
    this.suggestedList = m.data.results
  },
  methods: {
    async select(a) {
      this.selected = a.id
      const r = await api.get(`applicants/${a.id}/matching_vacancies/`)
      this.matches = r.data
    },
    suggested(vacancyId) {
      return this.alreadySuggested.some((m) => m.vacancy === vacancyId)
    },
    async suggest(v) {
      await api.post('vacancy-matches/', {
        applicant: this.selected,
        vacancy: v.id,
        suggested_at: new Date().toISOString().slice(0, 10),
      })
      const m = await api.get('vacancy-matches/')
      this.suggestedList = m.data.results
    },
  },
}
</script>
