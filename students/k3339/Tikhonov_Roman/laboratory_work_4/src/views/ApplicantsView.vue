<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="mr-4">Соискатели</h1>
      <v-btn color="primary" @click="openCreate">Добавить</v-btn>
    </div>
    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>

    <div class="d-flex align-center mb-4">
      <v-text-field v-model="searchLastName" label="Поиск по фамилии" class="mr-4" style="max-width: 240px" />
      <v-text-field v-model="searchAddress" label="Поиск по городу" style="max-width: 240px" />
    </div>

    <applicant-list :items="filteredItems" :professions="professions" :educations="educations" @open="openDetail" @edit="openEdit" @remove="remove" />

    <v-dialog v-model="dialog" max-width="640">
      <applicant-form :item="editing" :professions="professions" :educations="educations" @saved="onSaved" @cancel="dialog = false" />
    </v-dialog>
  </v-container>
</template>

<script>
import ApplicantForm from '@/components/ApplicantForm.vue'
import ApplicantList from '@/components/ApplicantList.vue'
import applicantsApi from '@/api/applicants'
import professionsApi from '@/api/professions'
import educationsApi from '@/api/educations'

export default {
  components: { ApplicantForm, ApplicantList },
  data() {
    return {
      items: [],
      professions: [],
      educations: [],
      error: '',
      dialog: false,
      editing: null,
      searchLastName: '',
      searchAddress: ''
    }
  },
  computed: {
    filteredItems() {
      const lastName = this.searchLastName.trim().toLowerCase()
      const city = this.searchAddress.trim().toLowerCase()
      return this.items.filter((item) =>
        (!lastName || item.last_name.toLowerCase().includes(lastName)) &&
        (!city || item.address.toLowerCase().includes(city))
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
        const [applicants, professions, educations] = await Promise.all([
          applicantsApi.list(),
          professionsApi.list(),
          educationsApi.list()
        ])
        this.items = applicants.data
        this.professions = professions.data
        this.educations = educations.data
      } catch (e) {
        this.error = 'Не удалось загрузить соискателей. Проверьте backend и CORS.'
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
    openDetail(item) {
      this.$router.push('/applicants/' + item.id)
    },
    async remove(item) {
      this.error = ''
      try {
        await applicantsApi.remove(item.id)
        await this.load()
      } catch (e) {
        this.error = 'Не удалось удалить соискателя. Возможно, у него есть связанные записи.'
      }
    },
    onSaved() {
      this.dialog = false
      this.load()
    }
  }
}
</script>
