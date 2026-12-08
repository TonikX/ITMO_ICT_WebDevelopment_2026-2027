<template>
  <h1 class="text-h4 mb-3">Вакансии</h1>

  <v-row class="mb-2" align="center">
    <v-col cols="12" md="4">
      <v-select
        v-model="filterState" label="Состояние" :items="states" clearable
        density="compact" hide-details
      />
    </v-col>
    <v-col cols="12" md="4">
      <v-select
        v-model="filterProfession" label="Профессия" :items="professions" clearable
        density="compact" hide-details
      />
    </v-col>
    <v-col cols="12" md="4" v-if="logged">
      <v-btn color="indigo-darken-3" block @click="openForm()">Добавить вакансию</v-btn>
    </v-col>
  </v-row>

  <v-table>
    <thead>
      <tr>
        <th>Профессия</th><th>Работодатель</th><th>Образование</th>
        <th>Стаж от</th><th>Разряд</th><th>Зарплата</th><th>Подано</th><th>Состояние</th>
        <th v-if="logged"></th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="v in filtered" :key="v.id">
        <td>{{ v.profession_name }}</td>
        <td>{{ v.employer_name }}</td>
        <td>{{ educationLabels[v.education] }}</td>
        <td>{{ v.min_experience }}</td>
        <td>{{ v.grade ?? '—' }}</td>
        <td>{{ v.salary }}</td>
        <td>{{ v.posted_at }}</td>
        <td><v-chip :color="stateColors[v.state]">{{ stateLabels[v.state] }}</v-chip></td>
        <td v-if="logged">
          <v-btn size="small" icon="mdi-pencil" variant="text" @click="openForm(v)" />
          <v-btn size="small" icon="mdi-delete" variant="text" color="red" @click="remove(v)" />
        </td>
      </tr>
    </tbody>
  </v-table>

  <v-dialog v-model="dialog" width="600">
    <v-card>
      <v-card-title>{{ form.id ? 'Редактировать' : 'Новая вакансия' }}</v-card-title>
      <v-card-text>
        <v-select v-model="form.employer" :items="employers" item-title="name" item-value="id" label="Работодатель" />
        <v-select v-model="form.profession" :items="professions" label="Профессия" />
        <v-select v-model="form.education" :items="educationOptions" item-title="label" item-value="value" label="Образование" />
        <v-text-field v-model.number="form.min_experience" label="Требуемый стаж (лет)" type="number" />
        <v-text-field v-model.number="form.grade" label="Требуемый разряд" type="number" />
        <v-text-field v-model.number="form.salary" label="Зарплата" type="number" />
        <v-text-field v-model="form.posted_at" label="Дата подачи" type="date" />
        <v-select v-model="form.state" :items="stateItems" item-title="label" item-value="value" label="Состояние" />
        <v-textarea v-model="form.extra_info" label="Дополнительная информация" rows="2" />
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn @click="dialog = false">Отмена</v-btn>
        <v-btn color="indigo-darken-3" @click="save">Сохранить</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script>
import api from '../api'

export default {
  data() {
    return {
      vacancies: [], professions: [], employers: [],
      filterState: null, filterProfession: null, dialog: false,
      form: {},
      logged: !!localStorage.getItem('token'),
      states: ['open', 'offered', 'closed'],
      stateItems: [
        { value: 'open', label: 'открыта' },
        { value: 'offered', label: 'предложена соискателю' },
        { value: 'closed', label: 'закрыта' },
      ],
      stateColors: { open: 'success', offered: 'warning', closed: 'grey' },
      stateLabels: { open: 'открыта', offered: 'предложена', closed: 'закрыта' },
      educationOptions: [
        { value: 'primary', label: 'начальное' },
        { value: 'secondary', label: 'среднее' },
        { value: 'vocational', label: 'среднее специальное' },
        { value: 'higher', label: 'высшее' },
      ],
      educationLabels: {
        primary: 'начальное', secondary: 'среднее',
        vocational: 'среднее специальное', higher: 'высшее',
      },
    }
  },
  computed: {
    filtered() {
      return this.vacancies.filter(
        (v) =>
          (!this.filterState || v.state === this.filterState) &&
          (!this.filterProfession || v.profession_name === this.filterProfession),
      )
    },
  },
  async mounted() {
    await this.reload()
    const [p, e] = await Promise.all([api.get('professions/'), api.get('employers/')])
    this.professions = p.data.results.map((x) => x.name)
    this.employers = e.data.results
  },
  methods: {
    async reload() {
      const r = await api.get('vacancies/')
      this.vacancies = r.data.results
    },
    openForm(v = null) {
      this.form = v
        ? { ...v }
        : { employer: null, profession: null, education: 'secondary', min_experience: 0,
            grade: null, salary: null, posted_at: new Date().toISOString().slice(0, 10),
            state: 'open', extra_info: '' }
      this.dialog = true
    },
    async save() {
      if (this.form.id) {
        await api.patch(`vacancies/${this.form.id}/`, this.form)
      } else {
        await api.post('vacancies/', this.form)
      }
      this.dialog = false
      await this.reload()
    },
    async remove(v) {
      await api.delete(`vacancies/${v.id}/`)
      await this.reload()
    },
  },
}
</script>
