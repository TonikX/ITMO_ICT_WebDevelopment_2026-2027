<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="mr-4">Работодатели</h1>
      <v-btn color="primary" @click="openCreate">Добавить</v-btn>
    </div>
    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
    <employer-list :items="items" @open="openDetail" @edit="openEdit" @remove="remove" />
    <v-dialog v-model="dialog" max-width="560">
      <employer-form :item="editing" @saved="onSaved" @cancel="dialog = false" />
    </v-dialog>
  </v-container>
</template>

<script>
import EmployerForm from '@/components/EmployerForm.vue'
import EmployerList from '@/components/EmployerList.vue'
import employersApi from '@/api/employers'

export default {
  components: { EmployerForm, EmployerList },
  data() {
    return { items: [], error: '', dialog: false, editing: null }
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      this.error = ''
      try {
        const response = await employersApi.list()
        this.items = response.data
      } catch (e) {
        this.error = 'Не удалось загрузить работодателей. Проверьте backend и CORS.'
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
      this.$router.push('/employers/' + item.id)
    },
    async remove(item) {
      this.error = ''
      try {
        await employersApi.remove(item.id)
        await this.load()
      } catch (e) {
        this.error = 'Не удалось удалить работодателя. Возможно, у него есть вакансии.'
      }
    },
    onSaved() {
      this.dialog = false
      this.load()
    }
  }
}
</script>
