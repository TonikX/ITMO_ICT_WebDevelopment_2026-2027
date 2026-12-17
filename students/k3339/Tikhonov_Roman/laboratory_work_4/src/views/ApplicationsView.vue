<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="mr-4">Заявки</h1>
      <v-btn color="primary" @click="openCreate">Добавить</v-btn>
    </div>
    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>

    <div class="d-flex align-center mb-4">
      <v-select v-model="filterStatus" :items="statuses" item-title="title" item-value="value" label="Статус" clearable class="mr-4" style="max-width: 220px" />
      <v-text-field v-model="filterDateFrom" label="Дата с" type="date" class="mr-4" style="max-width: 180px" />
      <v-text-field v-model="filterDateTo" label="Дата по" type="date" style="max-width: 180px" />
    </div>

    <application-list
      :items="filteredItems"
      :applicants="applicants"
      :vacancies="vacancies"
      :professions="professions"
      :employers="employers"
      @accept="accept"
      @reject="reject"
      @edit="openEdit"
      @remove="remove"
    />

    <v-dialog v-model="dialog" max-width="560">
      <application-form
        :item="editing"
        :applicants="applicants"
        :vacancies="vacancies"
        :professions="professions"
        :employers="employers"
        @saved="onSaved"
        @cancel="dialog = false"
      />
    </v-dialog>
  </v-container>
</template>

<script>
import ApplicationForm from '@/components/ApplicationForm.vue'
import ApplicationList from '@/components/ApplicationList.vue'
import applicationsApi from '@/api/applications'
import applicantsApi from '@/api/applicants'
import vacanciesApi from '@/api/vacancies'
import professionsApi from '@/api/professions'
import employersApi from '@/api/employers'
import { errorMessages } from '@/utils/errors'

export default {
  components: { ApplicationForm, ApplicationList },
  data() {
    return {
      items: [],
      applicants: [],
      vacancies: [],
      professions: [],
      employers: [],
      error: '',
      dialog: false,
      editing: null,
      filterStatus: null,
      filterDateFrom: '',
      filterDateTo: '',
      statuses: [
        { value: 'pending', title: 'на рассмотрении' },
        { value: 'accepted', title: 'принята' },
        { value: 'rejected', title: 'отклонена' }
      ]
    }
  },
  computed: {
    filteredItems() {
      return this.items.filter((item) =>
        (!this.filterStatus || item.status === this.filterStatus) &&
        (!this.filterDateFrom || item.offer_date >= this.filterDateFrom) &&
        (!this.filterDateTo || item.offer_date <= this.filterDateTo)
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
        const [applications, applicants, vacancies, professions, employers] = await Promise.all([
          applicationsApi.list(),
          applicantsApi.list(),
          vacanciesApi.list(),
          professionsApi.list(),
          employersApi.list()
        ])
        this.items = applications.data
        this.applicants = applicants.data
        this.vacancies = vacancies.data
        this.professions = professions.data
        this.employers = employers.data
      } catch (e) {
        this.error = 'Не удалось загрузить заявки. Проверьте backend и CORS.'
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
    async changeStatus(item, status) {
      this.error = ''
      try {
        await applicationsApi.patch(item.id, { status })
        await this.load()
      } catch (e) {
        this.error = errorMessages(e)[0]
      }
    },
    accept(item) {
      this.changeStatus(item, 'accepted')
    },
    reject(item) {
      this.changeStatus(item, 'rejected')
    },
    async remove(item) {
      this.error = ''
      try {
        await applicationsApi.remove(item.id)
        await this.load()
      } catch (e) {
        this.error = 'Не удалось удалить заявку.'
      }
    },
    onSaved() {
      this.dialog = false
      this.load()
    }
  }
}
</script>
