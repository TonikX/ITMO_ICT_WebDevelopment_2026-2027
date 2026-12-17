<template>
  <v-card>
    <v-card-title>{{ item ? 'Редактирование профессии' : 'Новая профессия' }}</v-card-title>
    <v-card-text>
      <v-form @submit.prevent="save">
        <v-text-field v-model="form.name" label="Название" required maxlength="128" />
        <v-text-field v-model="form.description" label="Описание" maxlength="255" />
        <v-alert v-for="message in errors" :key="message" type="error" class="mb-4">{{ message }}</v-alert>
      </v-form>
    </v-card-text>
    <v-card-actions>
      <v-spacer />
      <v-btn variant="text" @click="$emit('cancel')">Отмена</v-btn>
      <v-btn color="primary" :loading="saving" @click="save">Сохранить</v-btn>
    </v-card-actions>
  </v-card>
</template>

<script>
import professionsApi from '@/api/professions'
import { errorMessages } from '@/utils/errors'

export default {
  name: 'ProfessionForm',
  props: {
    item: {
      type: Object,
      default: null
    }
  },
  emits: ['saved', 'cancel'],
  data() {
    return { form: { name: '', description: '' }, errors: [], saving: false }
  },
  watch: {
    item: {
      immediate: true,
      handler(value) {
        this.form = value
          ? { name: value.name, description: value.description || '' }
          : { name: '', description: '' }
        this.errors = []
      }
    }
  },
  methods: {
    async save() {
      if (this.saving) return
      if (!this.form.name) {
        this.errors = ['Введите название']
        return
      }
      this.saving = true
      this.errors = []
      const data = {
        name: this.form.name,
        description: this.form.description
      }
      try {
        if (this.item) {
          await professionsApi.update(this.item.id, data)
        } else {
          await professionsApi.create(data)
        }
        this.$emit('saved')
      } catch (e) {
        this.errors = errorMessages(e)
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
