<template>
  <h1 class="text-h4 mb-3">Курсы повышения квалификации</h1>

  <v-table>
    <thead>
      <tr><th>Курс</th><th>Профессия</th><th>С</th><th>По</th><th>Записи</th><th></th></tr>
    </thead>
    <tbody>
      <tr v-for="c in courses" :key="c.id">
        <td>{{ c.name }}</td>
        <td>{{ c.profession_name }}</td>
        <td>{{ c.started_at }}</td>
        <td>{{ c.ended_at }}</td>
        <td>
          <v-btn size="small" variant="tonal" @click="openCourse(c)">
            записей: {{ countEnrollments(c.id) }}
          </v-btn>
        </td>
        <td>
          <v-btn size="small" icon="mdi-pencil" variant="text" @click="openForm(c)" />
          <v-btn size="small" icon="mdi-delete" variant="text" color="red" @click="remove(c)" />
        </td>
      </tr>
    </tbody>
  </v-table>

  <v-btn color="indigo-darken-3" class="mt-3" @click="openForm()">Добавить курс</v-btn>

  <v-dialog v-model="courseDialog" width="520">
    <v-card>
      <v-card-title>Курс</v-card-title>
      <v-card-text>
        <v-text-field v-model="form.name" label="Название" />
        <v-select v-model="form.profession" :items="professions" item-title="name" item-value="id" label="Профессия" />
        <v-text-field v-model="form.started_at" label="Дата начала" type="date" />
        <v-text-field v-model="form.ended_at" label="Дата окончания" type="date" />
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn @click="courseDialog = false">Отмена</v-btn>
        <v-btn color="indigo-darken-3" @click="saveCourse">Сохранить</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>

  <v-dialog v-model="enrollDialog" width="620">
    <v-card>
      <v-card-title>Записи на курс «{{ currentCourse?.name }}»</v-card-title>
      <v-card-text>
        <v-table density="compact">
          <thead><tr><th>Соискатель</th><th>Записан</th><th>Разряд</th><th></th></tr></thead>
          <tbody>
            <tr v-for="e in courseEnrollments" :key="e.id">
              <td>{{ e.applicant_name }}</td>
              <td>{{ e.enrolled_at }}</td>
              <td>
                <v-text-field
                  :model-value="e.result_grade" density="compact" hide-details type="number"
                  style="width: 70px" @update:model-value="e.result_grade = $event"
                />
              </td>
              <td>
                <v-btn size="small" @click="saveGrade(e)">сохранить</v-btn>
                <v-btn size="small" icon="mdi-delete" variant="text" color="red" @click="removeEnrollment(e)" />
              </td>
            </tr>
            <tr v-if="!courseEnrollments.length"><td colspan="4" class="text-muted">Записей нет</td></tr>
          </tbody>
        </v-table>

        <v-row class="mt-2" align="center">
          <v-col><v-select v-model="newEnrollment.applicant" :items="applicants" item-title="full_name" item-value="id" label="Соискатель" density="compact" /></v-col>
          <v-col><v-text-field v-model="newEnrollment.enrolled_at" label="Дата записи" type="date" density="compact" /></v-col>
          <v-col><v-btn @click="addEnrollment">записать</v-btn></v-col>
        </v-row>
      </v-card-text>
    </v-card>
  </v-dialog>
</template>

<script>
import api from '../api'

export default {
  data() {
    return {
      courses: [], professions: [], applicants: [], enrollments: [],
      courseDialog: false, enrollDialog: false, form: {}, currentCourse: null,
      courseEnrollments: [],
      newEnrollment: { applicant: null, enrolled_at: new Date().toISOString().slice(0, 10) },
    }
  },
  async mounted() {
    await this.reload()
    const [p, a] = await Promise.all([api.get('professions/'), api.get('applicants/')])
    this.professions = p.data.results
    this.applicants = a.data.results
  },
  methods: {
    async reload() {
      const [c, e] = await Promise.all([api.get('courses/'), api.get('enrollments/')])
      this.courses = c.data.results
      this.enrollments = e.data.results
    },
    countEnrollments(courseId) {
      return this.enrollments.filter((e) => e.course === courseId).length
    },
    openForm(c = null) {
      this.form = c
        ? { ...c }
        : { name: '', profession: null,
            started_at: new Date().toISOString().slice(0, 10),
            ended_at: new Date().toISOString().slice(0, 10) }
      this.courseDialog = true
    },
    async saveCourse() {
      if (this.form.id) {
        await api.patch(`courses/${this.form.id}/`, this.form)
      } else {
        await api.post('courses/', this.form)
      }
      this.courseDialog = false
      await this.reload()
    },
    async remove(c) {
      await api.delete(`courses/${c.id}/`)
      await this.reload()
    },
    async openCourse(c) {
      this.currentCourse = c
      const e = await api.get('enrollments/')
      this.courseEnrollments = e.data.results.filter((x) => x.course === c.id)
      this.enrollDialog = true
    },
    async addEnrollment() {
      await api.post('enrollments/', {
        applicant: this.newEnrollment.applicant,
        course: this.currentCourse.id,
        enrolled_at: this.newEnrollment.enrolled_at,
      })
      await this.openCourse(this.currentCourse)
      await this.reload()
    },
    async saveGrade(e) {
      await api.patch(`enrollments/${e.id}/`, { result_grade: e.result_grade })
    },
    async removeEnrollment(e) {
      await api.delete(`enrollments/${e.id}/`)
      await this.openCourse(this.currentCourse)
      await this.reload()
    },
  },
}
</script>
