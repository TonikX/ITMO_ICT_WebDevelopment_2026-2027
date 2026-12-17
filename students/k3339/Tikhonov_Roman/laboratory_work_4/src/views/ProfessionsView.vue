<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="mr-4">Профессии</h1>
      <v-btn color="primary" @click="openCreate">Добавить</v-btn>
    </div>
    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
    <profession-list :items="items" @edit="openEdit" @remove="remove" />
    <v-dialog v-model="dialog" max-width="520">
      <profession-form :item="editing" @saved="onSaved" @cancel="dialog = false" />
    </v-dialog>
  </v-container>
</template>

<script>
import ProfessionForm from '@/components/ProfessionForm.vue'
import ProfessionList from '@/components/ProfessionList.vue'
import professionsApi from '@/api/professions'

export default {
  components: { ProfessionForm, ProfessionList },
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
        const response = await professionsApi.list()
        this.items = response.data
      } catch (e) {
        this.error = 'Не удалось загрузить профессии. Проверьте backend и CORS.'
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
        await professionsApi.remove(item.id)
        await this.load()
      } catch (e) {
        this.error = 'Не удалось удалить профессию. Возможно, она используется.'
      }
    },
    onSaved() {
      this.dialog = false
      this.load()
    }
  }
}
</script>
