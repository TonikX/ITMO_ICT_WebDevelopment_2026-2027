<template>
  <v-container class="py-4">
    <v-alert v-if="errorMessage" type="error" class="mb-4">
      {{ errorMessage }}
    </v-alert>
    <v-alert v-if="successMessage" type="success" class="mb-4">
      {{ successMessage }}
    </v-alert>

    <v-form @submit.prevent="submit">
      <v-row>
        <v-col cols="12" md="4">
          <v-text-field v-model="form.route_number" label="Номер маршрута" required />
        </v-col>
        <v-col cols="12" md="4">
          <v-text-field v-model="form.start_point" label="Начальный пункт" required />
        </v-col>
        <v-col cols="12" md="4">
          <v-text-field v-model="form.end_point" label="Конечный пункт" required />
        </v-col>
        <v-col cols="12" md="3">
          <v-text-field v-model="form.movement_start" label="Начало движения" type="time" required />
        </v-col>
        <v-col cols="12" md="3">
          <v-text-field v-model="form.movement_end" label="Окончание движения" type="time" required />
        </v-col>
        <v-col cols="12" md="3">
          <v-text-field
            v-model="form.interval_minutes"
            label="Интервал, минут"
            type="number"
            min="1"
            required
          />
        </v-col>
        <v-col cols="12" md="3">
          <v-text-field
            v-model="form.duration_minutes"
            label="Продолжительность, минут"
            type="number"
            min="1"
            required
          />
        </v-col>
      </v-row>

      <v-btn type="submit" color="primary" :loading="saving">
        {{ isEditing ? 'Сохранить изменения' : 'Создать маршрут' }}
      </v-btn>
    </v-form>
  </v-container>
</template>

<script>
import api from '@/api'

const emptyForm = () => ({
  route_number: '',
  start_point: '',
  end_point: '',
  movement_start: '',
  movement_end: '',
  interval_minutes: '',
  duration_minutes: '',
})

export default {
  name: 'RouteForm',
  props: {
    route: {
      type: Object,
      default: null,
    },
  },
  emits: ['saved'],
  data() {
    return {
      form: emptyForm(),
      saving: false,
      errorMessage: '',
      successMessage: '',
    }
  },
  computed: {
    isEditing() {
      return Boolean(this.route?.id)
    },
  },
  watch: {
    route: {
      immediate: true,
      handler(route) {
        this.form = {
          ...emptyForm(),
          ...(route || {}),
          movement_start: route?.movement_start?.slice(0, 5) || '',
          movement_end: route?.movement_end?.slice(0, 5) || '',
        }
      },
    },
  },
  methods: {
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
          route_number: this.form.route_number.trim(),
          start_point: this.form.start_point.trim(),
          end_point: this.form.end_point.trim(),
          movement_start: this.form.movement_start,
          movement_end: this.form.movement_end,
          interval_minutes: Number(this.form.interval_minutes),
          duration_minutes: Number(this.form.duration_minutes),
        }

        let response
        if (this.isEditing) {
          response = await api.patch(`/api/routes/${this.route.id}/`, payload)
        } else {
          response = await api.post('/api/routes/', payload)
          this.form = emptyForm()
        }

        this.successMessage = this.isEditing
          ? 'Данные маршрута сохранены.'
          : 'Маршрут создан.'
        this.$emit('saved', response.data)
      } catch (error) {
        this.errorMessage = this.formatError(
          error,
          this.isEditing ? 'Не удалось сохранить данные маршрута.' : 'Не удалось создать маршрут.'
        )
      } finally {
        this.saving = false
      }
    },
  },
}
</script>
