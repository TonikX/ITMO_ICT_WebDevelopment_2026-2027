<template>
  <v-card>
    <v-card-title class="d-flex align-center justify-space-between">
      <div>
        <div class="text-caption text-medium-emphasis">{{ formDateLabel }}</div>
        <div class="text-h6">{{ title }}</div>
      </div>
      <v-btn variant="text" aria-label="Закрыть" @click="$emit('cancel')">Закрыть</v-btn>
    </v-card-title>

    <v-card-text>
      <v-alert
        v-if="errorMessage"
        class="mb-4"
        type="error"
        variant="tonal"
        closable
        @click:close="errorMessage = ''"
      >
        {{ errorMessage }}
      </v-alert>
      <v-alert v-if="conflictMessage" class="mb-4" type="warning" variant="tonal">
        {{ conflictMessage }}
      </v-alert>

      <v-form @submit.prevent="submit">
        <v-row>
          <v-col cols="12" sm="6">
            <v-select
              v-model="form.route"
              :items="routeOptions"
              item-title="label"
              item-value="id"
              label="Маршрут"
              :rules="[requiredRule]"
              required
            />
          </v-col>
          <v-col cols="12" sm="6">
            <v-text-field v-model="form.work_date" label="Дата" type="date" readonly />
          </v-col>
          <v-col cols="12" sm="6">
            <v-select
              v-model="form.driver"
              :items="driverOptions"
              item-title="label"
              item-value="id"
              label="Водитель"
              :rules="[requiredRule]"
              required
            />
          </v-col>
          <v-col cols="12" sm="6">
            <v-select
              v-model="form.bus"
              :items="busOptions"
              item-title="label"
              item-value="id"
              label="Автобус"
              :rules="[requiredRule]"
              required
            />
          </v-col>
          <v-col cols="12" sm="6">
            <v-text-field
              v-model="form.shift_start"
              label="Начало смены"
              type="time"
              :rules="[requiredRule]"
              required
            />
          </v-col>
          <v-col cols="12" sm="6">
            <v-text-field
              v-model="form.shift_end"
              label="Окончание смены"
              type="time"
              :rules="[requiredRule]"
              required
            />
          </v-col>
          <v-col cols="12">
            <v-textarea
              v-model="form.note"
              label="Комментарий"
              hint="Например, причина замены или особенности смены"
              persistent-hint
              rows="2"
              maxlength="1000"
              auto-grow
            />
          </v-col>
        </v-row>

        <v-card-actions class="px-0 pb-0">
          <v-spacer />
          <v-btn variant="text" :disabled="saving" @click="$emit('cancel')">Отмена</v-btn>
          <v-btn
            type="submit"
            color="primary"
            :loading="saving"
            :disabled="Boolean(conflictMessage)"
          >
            {{ isEditing ? 'Сохранить изменения' : 'Создать назначение' }}
          </v-btn>
        </v-card-actions>
      </v-form>
    </v-card-text>
  </v-card>
</template>

<script>
import api from '@/api'

const emptyForm = () => ({
  driver: null,
  bus: null,
  route: null,
  work_date: '',
  shift_start: '',
  shift_end: '',
  note: '',
})

function formatError(error) {
  const data = error.response?.data
  if (!data) return error.message || 'Не удалось сохранить назначение.'
  if (typeof data === 'string') return data
  if (data.detail) return data.detail
  return Object.entries(data)
    .map(([field, messages]) => {
      const text = Array.isArray(messages) ? messages.join(', ') : messages
      return `${field}: ${text}`
    })
    .join('; ')
}

export default {
  name: 'ScheduleForm',
  props: {
    schedule: {
      type: Object,
      default: null,
    },
    schedules: {
      type: Array,
      default: () => [],
    },
    drivers: {
      type: Array,
      default: () => [],
    },
    buses: {
      type: Array,
      default: () => [],
    },
    busTypes: {
      type: Array,
      default: () => [],
    },
    routes: {
      type: Array,
      default: () => [],
    },
    date: {
      type: String,
      required: true,
    },
    action: {
      type: String,
      default: 'edit',
      validator: (value) => ['edit', 'driver', 'bus', 'create'].includes(value),
    },
  },
  emits: ['saved', 'cancel'],
  data() {
    return {
      form: emptyForm(),
      saving: false,
      errorMessage: '',
      requiredRule: (value) => Boolean(value) || 'Обязательное поле.',
    }
  },
  computed: {
    isEditing() {
      return Boolean(this.schedule?.id)
    },
    title() {
      if (!this.isEditing) return 'Новое назначение'
      if (this.action === 'driver') return 'Замена водителя'
      if (this.action === 'bus') return 'Замена автобуса'
      return 'Изменить назначение'
    },
    formDateLabel() {
      return this.form.work_date
        ? new Date(`${this.form.work_date}T00:00:00`).toLocaleDateString('ru-RU', {
            day: 'numeric',
            month: 'long',
            year: 'numeric',
          })
        : 'График смен'
    },
    routeOptions() {
      return this.routes.map((route) => ({
        ...route,
        label: `${route.route_number} · ${route.start_point} — ${route.end_point}`,
      }))
    },
    driverOptions() {
      return this.drivers.map((driver) => ({
        ...driver,
        label: [driver.surname, driver.name, driver.patronymic].filter(Boolean).join(' '),
      }))
    },
    busOptions() {
      return this.buses.map((bus) => ({
        ...bus,
        label: `${bus.registration_number} · ${this.busTypeName(bus.bus_type)}`,
      }))
    },
    conflictMessage() {
      if (!this.form.driver || !this.form.bus || !this.form.shift_start || !this.form.shift_end) {
        return ''
      }
      if (this.form.shift_start >= this.form.shift_end) {
        return 'Окончание смены должно быть позже её начала.'
      }

      const conflict = this.schedules.find((schedule) => {
        if (schedule.id === this.schedule?.id) return false
        const sameDate = schedule.work_date === this.form.work_date
        const overlap =
          this.form.shift_start < schedule.shift_end &&
          this.form.shift_end > schedule.shift_start
        const sameResource =
          String(schedule.driver) === String(this.form.driver) ||
          String(schedule.bus) === String(this.form.bus)
        return sameDate && overlap && sameResource
      })

      if (!conflict) return ''
      const driverBusy = String(conflict.driver) === String(this.form.driver)
      const busyResource = driverBusy ? 'водитель' : 'автобус'
      return `Этот ${busyResource} уже назначен на пересекающуюся смену (${conflict.shift_start.slice(0, 5)}–${conflict.shift_end.slice(0, 5)}).`
    },
  },
  watch: {
    schedule: {
      immediate: true,
      handler(schedule) {
        this.errorMessage = ''
        this.form = {
          ...emptyForm(),
          ...(schedule || {}),
          driver: schedule ? Number(schedule.driver) : null,
          bus: schedule ? Number(schedule.bus) : null,
          route: schedule ? Number(schedule.route) : null,
          work_date: schedule?.work_date || this.date,
          shift_start: schedule?.shift_start?.slice(0, 5) || '',
          shift_end: schedule?.shift_end?.slice(0, 5) || '',
          note: schedule?.note || '',
        }
      },
    },
    date(value) {
      if (!this.isEditing) this.form.work_date = value
    },
  },
  methods: {
    busTypeName(id) {
      const busType = this.busTypes.find((item) => String(item.id) === String(id))
      return busType?.type_name || `тип ${id}`
    },
    async submit() {
      if (this.saving || this.conflictMessage) return

      this.saving = true
      this.errorMessage = ''
      const payload = {
        driver: Number(this.form.driver),
        bus: Number(this.form.bus),
        route: Number(this.form.route),
        work_date: this.form.work_date,
        shift_start: this.form.shift_start,
        shift_end: this.form.shift_end,
        note: this.form.note.trim(),
      }

      try {
        const response = this.isEditing
          ? await api.patch(`/api/schedules/${this.schedule.id}/`, payload)
          : await api.post('/api/schedules/', payload)
        this.$emit('saved', response.data)
      } catch (error) {
        this.errorMessage = formatError(error)
      } finally {
        this.saving = false
      }
    },
  },
}
</script>
