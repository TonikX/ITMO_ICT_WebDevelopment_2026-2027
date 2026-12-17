<template>
  <form @submit.prevent="save">
    <h2 class="text-h6 mb-5">{{ title }}</h2>
    <v-row>
      <slot />
    </v-row>
    <v-alert v-if="error" type="error" class="mt-5">{{ error }}</v-alert>
    <div class="mt-6">
      <v-btn type="submit" color="primary" :disabled="saving">Сохранить</v-btn>
      <v-btn type="button" class="ml-2" variant="text" :disabled="saving" @click="$emit('cancel')">Отмена</v-btn>
    </div>
  </form>
</template>

<script>
import { saveRecord, errorMessage } from '@/api'

export default {
  props: { title: String, url: String, id: Number, fields: Object },
  emits: ['saved', 'cancel'],
  data() {
    return { saving: false, error: '' }
  },
  methods: {
    async save() {
      if (this.saving) return
      this.error = ''
      this.saving = true
      try {
        await saveRecord(this.url, this.id, this.fields)
        this.$emit('saved')
      } catch (error) {
        this.error = errorMessage(error)
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
