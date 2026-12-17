<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="mr-4">Уровни образования</h1>
      <v-btn color="primary" @click="openCreate">Добавить</v-btn>
    </div>
    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
    <education-list :items="items" @edit="openEdit" @remove="remove" />
    <v-dialog v-model="dialog" max-width="520">
      <education-form :item="editing" @saved="onSaved" @cancel="dialog = false" />
    </v-dialog>
  </v-container>
</template>

<script>
import EducationForm from '@/components/EducationForm.vue'
import EducationList from '@/components/EducationList.vue'
import educationsApi from '@/api/educations'

export default {
  components: { EducationForm, EducationList },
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
        const response = await educationsApi.list()
        this.items = response.data
      } catch (e) {
        this.error = 'Не удалось загрузить уровни образования. Проверьте backend и CORS.'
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
    async remove(item) {
      this.error = ''
      try {
        await educationsApi.remove(item.id)
        await this.load()
      } catch (e) {
        this.error = 'Не удалось удалить уровень. Возможно, он используется.'
      }
    },
    onSaved() {
      this.dialog = false
      this.load()
    }
  }
}
</script>
