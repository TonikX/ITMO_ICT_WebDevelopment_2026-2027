<template>
  <v-card>
    <v-card-title>{{ item ? 'Редактирование уровня' : 'Новый уровень' }}</v-card-title>
    <v-card-text>
      <v-form @submit.prevent="save">
        <v-text-field v-model="form.level" label="Уровень" required maxlength="32" />
        <v-text-field v-model="form.priority" label="Приоритет (чем больше, тем выше)" required type="number" />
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
import educationsApi from '@/api/educations'
import { errorMessages } from '@/utils/errors'

export default {
  name: 'EducationForm',
  props: {
    item: {
      type: Object,
      default: null
    }
  },
  emits: ['saved', 'cancel'],
  data() {
    return { form: { level: '', priority: '' }, errors: [], saving: false }
  },
  watch: {
    item: {
      immediate: true,
      handler(value) {
        this.form = value
          ? { level: value.level, priority: String(value.priority) }
          : { level: '', priority: '' }
        this.errors = []
      }
    }
  },
  methods: {
    async save() {
      if (this.saving) return
      if (!this.form.level || this.form.priority === '') {
        this.errors = ['Заполните все поля']
        return
      }
      this.saving = true
      this.errors = []
      const data = {
        level: this.form.level,
        priority: Number(this.form.priority)
      }
      try {
        if (this.item) {
          await educationsApi.update(this.item.id, data)
        } else {
          await educationsApi.create(data)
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
