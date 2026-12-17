<template>
  <v-container class="py-8">
    <v-alert v-if="errorMessage" type="error" class="mb-4">
      {{ errorMessage }}
    </v-alert>
    <v-alert v-if="successMessage" type="success" class="mb-4">
      {{ successMessage }}
    </v-alert>

    <v-form @submit.prevent="submit">
      <v-row>
        <v-col cols="12" md="6">
          <v-text-field
            v-model="form.registration_number"
            label="Регистрационный номер"
            hint="Например, А123ВС 77"
            persistent-hint
            required
          ></v-text-field>
        </v-col>
        <v-col cols="12" md="6">
          <v-select
            v-model="form.bus_type"
            :items="busTypes"
            item-title="type_name"
            item-value="id"
            label="Тип автобуса"
            required
          ></v-select>
        </v-col>
      </v-row>

      <v-btn type="submit" color="primary" :loading="saving">
        {{ isEditing ? 'Сохранить изменения' : 'Создать автобус' }}
      </v-btn>
    </v-form>
  </v-container>
</template>

<script>
import api from '@/api'

const emptyForm = () => ({
  registration_number: '',
  bus_type: null,
})

export default {
  name: 'BusForm',
  props: {
    bus: {
      type: Object,
      default: null,
    },
  },
  emits: ['saved'],
  data() {
    return {
      form: emptyForm(),
      busTypes: [],
      saving: false,
      errorMessage: '',
      successMessage: '',
    }
  },
  computed: {
    isEditing() {
      return Boolean(this.bus?.id)
    },
  },
  watch: {
    bus: {
      immediate: true,
      handler(bus) {
        this.form = { ...emptyForm(), ...(bus || {}) }
      },
    },
  },
  methods: {
    async fetchBusTypes() {
      try {
        const response = await api.get('/api/bus-types/')
        this.busTypes = response.data
      } catch (error) {
        this.errorMessage = this.formatError(error, 'Не удалось загрузить типы автобусов.')
      }
    },
    formatError(error, fallback) {
      const data = error.response?.data
      if (!data) return fallback
      if (typeof data === 'string') return data
      return Object.entries(data)
        .map(([field, messages]) => `${field}: ${Array.isArray(messages) ? messages.join(', ') : messages}`)
        .join('; ')
    },
    async submit() {
      if (this.saving) return

      this.saving = true
      this.errorMessage = ''
      this.successMessage = ''
      try {
        const payload = {
          registration_number: this.form.registration_number.trim(),
          bus_type: Number(this.form.bus_type),
        }

        let response
        if (this.isEditing) {
          response = await api.patch(`/api/buses/${this.bus.id}/`, payload)
        } else {
          response = await api.post('/api/buses/', payload)
          this.form = emptyForm()
        }

        this.successMessage = this.isEditing
          ? 'Данные автобуса сохранены.'
          : 'Автобус создан.'
        this.$emit('saved', response.data)
      } catch (error) {
        this.errorMessage = this.formatError(
          error,
          this.isEditing ? 'Не удалось сохранить данные автобуса.' : 'Не удалось создать автобус.'
        )
      } finally {
        this.saving = false
      }
    },
  },
  mounted() {
    this.fetchBusTypes()
  },
}
</script>
