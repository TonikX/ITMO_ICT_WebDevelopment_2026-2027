<template>
  <form @submit.prevent="createGuest">
    <h2>Новый гость</h2>
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <v-text-field v-model.trim="guest.last_name" label="Фамилия" maxlength="18" required />
    <v-text-field v-model.trim="guest.first_name" label="Имя" maxlength="18" required />
    <v-text-field v-model.trim="guest.middle_name" label="Отчество" maxlength="18" required />
    <v-text-field v-model.trim="guest.city" label="Город" maxlength="18" required />
    <v-text-field v-model="guest.passport" label="Паспорт" inputmode="numeric"
                  pattern="[0-9]{10}" required
                  :rules="[value => /^[0-9]{10}$/.test(value)]" />
    <v-btn type="submit" color="primary" :loading="saving">Сохранить</v-btn>
    <v-btn variant="text" @click="$emit('cancel')">Отмена</v-btn>
  </form>
</template>

<script>
import api, { errorText } from '@/api'

export default {
  emits: ['created', 'cancel'],
  data() {
    return { guest: {}, error: '', saving: false }
  },
  methods: {
    async createGuest() {
      if (this.saving) return
      this.saving = true
      try {
        const response = await api.post('guests/create/', this.guest)
        this.$emit('created', response.data)
      } catch (e) {
        this.error = errorText(e)
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
