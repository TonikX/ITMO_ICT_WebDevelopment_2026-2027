<template>
  <v-card>
    <v-card-title>{{ item ? 'Редактирование курса' : 'Новый курс' }}</v-card-title>
    <v-card-text>
      <v-form @submit.prevent="save">
        <v-text-field v-model="form.name" label="Название курса" required maxlength="255" />
        <v-select v-model="form.profession" :items="professions" item-title="name" item-value="id" label="Профессия переквалификации" required />
        <v-text-field v-model="form.duration_hours" label="Длительность (часов)" required type="number" />
        <v-text-field v-model="form.description" label="Описание" maxlength="1000" />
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
import coursesApi from '@/api/courses'
import { errorMessages } from '@/utils/errors'

export default {
  name: 'CourseForm',
  props: {
    item: {
      type: Object,
      default: null
    },
    professions: {
      type: Array,
      required: true
    }
  },
  emits: ['saved', 'cancel'],
  data() {
    return { form: { name: '', profession: null, duration_hours: '', description: '' }, errors: [], saving: false }
  },
  watch: {
    item: {
      immediate: true,
      handler(value) {
        this.form = value
          ? {
              name: value.name,
              profession: value.profession,
              duration_hours: String(value.duration_hours),
              description: value.description || ''
            }
          : { name: '', profession: null, duration_hours: '', description: '' }
        this.errors = []
      }
    }
  },
  methods: {
    async save() {
      if (this.saving) return
      if (!this.form.name || !this.form.profession || this.form.duration_hours === '') {
        this.errors = ['Заполните название, профессию и длительность']
        return
      }
      this.saving = true
      this.errors = []
      const data = {
        name: this.form.name,
        profession: this.form.profession,
        duration_hours: Number(this.form.duration_hours),
        description: this.form.description
      }
      try {
        if (this.item) {
          await coursesApi.update(this.item.id, data)
        } else {
          await coursesApi.create(data)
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
