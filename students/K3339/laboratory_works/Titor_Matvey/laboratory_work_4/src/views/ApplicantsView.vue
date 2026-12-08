<template>
  <h1 class="text-h4 mb-3">Соискатели</h1>

  <v-table>
    <thead>
      <tr>
        <th>ФИО</th><th>Профессия</th><th>Образование</th><th>Разряд</th>
        <th>Стаж</th><th>Последняя ЗП</th><th>Регистрация</th><th></th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="a in applicants" :key="a.id" @click="open(a)" class="row-link">
        <td>{{ a.full_name }}</td>
        <td>{{ a.profession_name }}</td>
        <td>{{ educationLabels[a.education] }}</td>
        <td>{{ a.grade ?? '—' }}</td>
        <td>{{ a.experience_years }}</td>
        <td>{{ a.last_salary ?? '—' }}</td>
        <td>{{ a.registered_at }}</td>
        <td><v-btn size="small" icon="mdi-delete" variant="text" color="red" @click.stop="remove(a)" /></td>
      </tr>
    </tbody>
  </v-table>

  <v-btn color="indigo-darken-3" class="mt-3" @click="openNew">Добавить соискателя</v-btn>

  <v-dialog v-model="dialog" width="700">
    <v-card>
      <v-card-title>Соискатель</v-card-title>
      <v-card-text>
        <v-text-field v-model="form.full_name" label="ФИО" />
        <v-text-field v-model="form.birth_date" label="Дата рождения" type="date" />
        <v-text-field v-model="form.passport" label="Паспорт" />
        <v-select v-model="form.profession" :items="professions" item-title="name" item-value="id" label="Профессия" />
        <v-select v-model="form.education" :items="educationOptions" item-title="label" item-value="value" label="Образование" />
        <v-text-field v-model.number="form.grade" label="Разряд" type="number" />
        <v-text-field v-model.number="form.experience_years" label="Стаж (лет)" type="number" />
        <v-text-field v-model.number="form.last_salary" label="Последняя зарплата" type="number" />
        <v-text-field v-model="form.registered_at" label="Дата регистрации" type="date" />

        <h3 class="text-h6 mt-4">Места работы (резюме)</h3>
        <v-table v-if="form.id" density="compact">
          <thead><tr><th>Организация</th><th>Должность</th><th>С</th><th>По</th><th></th></tr></thead>
          <tbody>
            <tr v-for="w in workList" :key="w.id">
              <td>{{ w.company }}</td><td>{{ w.position }}</td>
              <td>{{ w.started_at }}</td><td>{{ w.ended_at ?? 'по н.в.' }}</td>
              <td><v-btn size="small" icon="mdi-delete" variant="text" color="red" @click="removeWork(w)" /></td>
            </tr>
          </tbody>
        </v-table>
        <v-row v-if="form.id" class="mt-1" align="center">
          <v-col><v-text-field v-model="newWork.company" label="Организация" density="compact" /></v-col>
          <v-col><v-text-field v-model="newWork.position" label="Должность" density="compact" /></v-col>
          <v-col><v-text-field v-model="newWork.started_at" label="С" type="date" density="compact" /></v-col>
          <v-col><v-btn @click="addWork">+</v-btn></v-col>
        </v-row>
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
      applicants: [], professions: [], dialog: false, form: {}, workList: [],
      newWork: { company: '', position: '', started_at: new Date().toISOString().slice(0, 10) },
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
  async mounted() {
    await this.reload()
    const p = await api.get('professions/')
    this.professions = p.data.results
  },
  methods: {
    async reload() {
      const r = await api.get('applicants/')
      this.applicants = r.data.results
    },
    openNew() {
      this.form = {
        full_name: '', birth_date: '', passport: '', profession: null,
        education: 'secondary', grade: null, experience_years: 0,
        last_salary: null, registered_at: new Date().toISOString().slice(0, 10),
      }
      this.workList = []
      this.dialog = true
    },
    async open(a) {
      const r = await api.get(`applicants/${a.id}/`)
      this.form = { ...r.data }
      this.workList = r.data.work_experiences
      this.dialog = true
    },
    async save() {
      if (this.form.id) {
        await api.patch(`applicants/${this.form.id}/`, this.form)
      } else {
        await api.post('applicants/', this.form)
      }
      this.dialog = false
      await this.reload()
    },
    async remove(a) {
      await api.delete(`applicants/${a.id}/`)
      await this.reload()
    },
    async addWork() {
      await api.post('work-experiences/', { ...this.newWork, applicant: this.form.id })
      const r = await api.get(`applicants/${this.form.id}/`)
      this.workList = r.data.work_experiences
      this.newWork = { company: '', position: '', started_at: new Date().toISOString().slice(0, 10) }
    },
    async removeWork(w) {
      await api.delete(`work-experiences/${w.id}/`)
      this.workList = this.workList.filter((x) => x.id !== w.id)
    },
  },
}
</script>

<style scoped>
.row-link { cursor: pointer; }
</style>
