<template>
  <h1 class="text-h4 mb-3">Запросы и отчёты</h1>

  <v-row>
    <v-col cols="12" md="3">
      <v-btn block class="mb-2" color="indigo-darken-3" @click="load('professions/unrepresented/', 'Профессии без вакансий')">
        Профессии без вакансий
      </v-btn>
      <v-btn block class="mb-2" color="indigo-darken-3" @click="load('vacancies/premium/', 'Вакансии: высшее образование, ЗП 5000–60000')">
        Высшее образование, 5000–60000
      </v-btn>
      <v-btn block class="mb-2" color="indigo-darken-3" @click="load('vacancies/unclosed_days/', 'Незакрытые вакансии и дней с подачи')">
        Незакрытые вакансии (дни)
      </v-btn>
      <v-btn block color="indigo-darken-3" @click="loadEmployers('Отчёт: открытые вакансии по работодателям')">
        Отчёт по работодателям
      </v-btn>
    </v-col>

    <v-col cols="12" md="9">
      <v-card v-if="title">
        <v-card-title>{{ title }}</v-card-title>
        <v-card-text>
          <v-alert v-if="!rows.length" type="info" density="compact">Данных нет</v-alert>
          <v-table v-else density="compact">
            <thead><tr><th v-for="key in columns" :key="key">{{ key }}</th></tr></thead>
            <tbody>
              <tr v-for="(row, i) in rows" :key="i">
                <td v-for="key in columns" :key="key">{{ row[key] }}</td>
              </tr>
            </tbody>
          </v-table>
        </v-card-text>
      </v-card>
      <v-alert v-else type="info">Выберите запрос слева</v-alert>
    </v-col>
  </v-row>
</template>

<script>
import api from '../api'

export default {
  data() {
    return { title: '', rows: [], columns: [] }
  },
  methods: {
    async load(url, title) {
      const r = await api.get(url)
      const data = Array.isArray(r.data) ? r.data : r.data.results
      this.title = title
      this.rows = data
      this.columns = data.length ? Object.keys(data[0]) : []
    },
    async loadEmployers(title) {
      const r = await api.get('employers/')
      const data = r.data.results
      this.title = title
      this.rows = data.map((e) => ({
        employer: e.name,
        contact: e.contact_person,
        phone: e.phone,
        open_vacancies: e.open_vacancies_count,
      }))
      this.columns = Object.keys(this.rows[0] || { employer: '', contact: '', phone: '', open_vacancies: '' })
    },
  },
}
</script>
