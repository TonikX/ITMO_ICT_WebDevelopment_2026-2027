<template>
  <v-card>
    <v-card-title>{{ item ? 'Редактирование организации' : 'Новая организация' }}</v-card-title>
    <v-card-text>
      <v-form @submit.prevent="save">
        <v-text-field v-model="form.name" label="Название" required maxlength="255" />
        <v-text-field v-model="form.address" label="Адрес" required maxlength="255" />
        <v-text-field v-model="form.contact_person" label="Контактное лицо" required maxlength="128" />
        <v-text-field v-model="form.phone" label="Телефон" required maxlength="20" />
        <v-text-field v-model="form.email" label="Электронная почта" maxlength="128" />
        <v-text-field v-model="form.inn" label="ИНН" required maxlength="12" />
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
import employersApi from '@/api/employers'
import { errorMessages } from '@/utils/errors'

export default {
  name: 'EmployerForm',
  props: {
    item: {
      type: Object,
      default: null
    }
  },
  emits: ['saved', 'cancel'],
  data() {
    return {
      form: { name: '', address: '', contact_person: '', phone: '', email: '', inn: '' },
      errors: [],
      saving: false
    }
  },
  watch: {
    item: {
      immediate: true,
      handler(value) {
        this.form = value
          ? {
              name: value.name,
              address: value.address,
              contact_person: value.contact_person,
              phone: value.phone,
              email: value.email || '',
              inn: value.inn
            }
          : { name: '', address: '', contact_person: '', phone: '', email: '', inn: '' }
        this.errors = []
      }
    }
  },
  methods: {
    async save() {
      if (this.saving) return
      const required = ['name', 'address', 'contact_person', 'phone', 'inn']
      if (required.some((field) => !this.form[field])) {
        this.errors = ['Заполните обязательные поля']
        return
      }
      this.saving = true
      this.errors = []
      const data = { ...this.form }
      try {
        if (this.item) {
          await employersApi.update(this.item.id, data)
        } else {
          await employersApi.create(data)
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
