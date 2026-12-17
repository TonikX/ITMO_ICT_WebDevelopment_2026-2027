<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="mr-4">Курсы переквалификации</h1>
      <v-btn color="primary" @click="openCreateCourse">Добавить курс</v-btn>
    </div>
    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
    <course-list :items="courses" :professions="professions" @edit="openEditCourse" @remove="removeCourse" />

    <h2 class="mt-8 mb-4">Записи на курсы</h2>
    <div class="mb-4">
      <v-btn color="primary" @click="openCreateEnrollment">Записать соискателя</v-btn>
    </div>
    <enrollment-list :items="enrollments" :courses="courses" :applicants="applicants" @edit="openEditEnrollment" @remove="removeEnrollment" />

    <v-dialog v-model="courseDialog" max-width="560">
      <course-form :item="editingCourse" :professions="professions" @saved="onSaved" @cancel="courseDialog = false" />
    </v-dialog>
    <v-dialog v-model="enrollmentDialog" max-width="560">
      <enrollment-form :item="editingEnrollment" :courses="courses" :applicants="applicants" @saved="onSaved" @cancel="enrollmentDialog = false" />
    </v-dialog>
  </v-container>
</template>

<script>
import CourseForm from '@/components/CourseForm.vue'
import CourseList from '@/components/CourseList.vue'
import EnrollmentForm from '@/components/EnrollmentForm.vue'
import EnrollmentList from '@/components/EnrollmentList.vue'
import coursesApi from '@/api/courses'
import enrollmentsApi from '@/api/enrollments'
import professionsApi from '@/api/professions'
import applicantsApi from '@/api/applicants'

export default {
  components: { CourseForm, CourseList, EnrollmentForm, EnrollmentList },
  data() {
    return {
      courses: [],
      enrollments: [],
      professions: [],
      applicants: [],
      error: '',
      courseDialog: false,
      enrollmentDialog: false,
      editingCourse: null,
      editingEnrollment: null
    }
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      this.error = ''
      try {
        const [courses, enrollments, professions, applicants] = await Promise.all([
          coursesApi.list(),
          enrollmentsApi.list(),
          professionsApi.list(),
          applicantsApi.list()
        ])
        this.courses = courses.data
        this.enrollments = enrollments.data
        this.professions = professions.data
        this.applicants = applicants.data
      } catch (e) {
        this.error = 'Не удалось загрузить курсы. Проверьте backend и CORS.'
      }
    },
    openCreateCourse() {
      this.editingCourse = null
      this.courseDialog = true
    },
    openEditCourse(item) {
      this.editingCourse = item
      this.courseDialog = true
    },
    async removeCourse(item) {
      this.error = ''
      try {
        await coursesApi.remove(item.id)
        await this.load()
      } catch (e) {
        this.error = 'Не удалось удалить курс. Возможно, на него есть записи.'
      }
    },
    openCreateEnrollment() {
      this.editingEnrollment = null
      this.enrollmentDialog = true
    },
    openEditEnrollment(item) {
      this.editingEnrollment = item
      this.enrollmentDialog = true
    },
    async removeEnrollment(item) {
      this.error = ''
      try {
        await enrollmentsApi.remove(item.id)
        await this.load()
      } catch (e) {
        this.error = 'Не удалось удалить запись.'
      }
    },
    onSaved() {
      this.courseDialog = false
      this.enrollmentDialog = false
      this.load()
    }
  }
}
</script>
