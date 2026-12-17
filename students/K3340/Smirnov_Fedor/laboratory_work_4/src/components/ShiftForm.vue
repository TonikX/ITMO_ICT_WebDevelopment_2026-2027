<template>
  <form @submit.prevent="save">
    <h2 class="text-h6 mb-5">{{ shift.schedule_id ? 'Изменение смены' : 'Новая смена' }}</h2>
    <v-row>
      <v-col cols="12" md="3">
        <v-select v-model="shift.shift_number" label="Смена"
                  :items="[{ title: 'Первая', value: 1 }, { title: 'Вторая', value: 2 }]" />
      </v-col>
      <v-col cols="12" md="6">
        <v-select v-model="shift.route" label="Маршрут" :items="routes" item-value="route_id" required
                  :item-title="route => '№ ' + route.route_number + ' · ' + route.start_stop + ' — ' + route.end_stop" />
      </v-col>
      <v-col cols="12" md="3">
        <v-select v-model="shift.result" label="Статус" :items="statuses" />
      </v-col>
      <v-col cols="12" sm="6">
        <v-select v-model="shift.planned_driver" label="Водитель по плану" :items="drivers"
                  :item-title="driverName" item-value="employee_number" required />
      </v-col>
      <v-col cols="12" sm="6">
        <v-select v-model="shift.planned_bus" label="Автобус по плану" :items="buses" item-title="plate" item-value="bus_id" required />
      </v-col>
      <template v-if="shift.result === 'operated'">
        <v-col cols="12" sm="6">
          <v-select v-model="shift.actual_driver" label="Водитель на линии" :items="drivers"
                    :item-title="driverName" item-value="employee_number" required />
        </v-col>
        <v-col cols="12" sm="6">
          <v-select v-model="shift.actual_bus" label="Автобус на линии" :items="buses" item-title="plate" item-value="bus_id" required />
        </v-col>
      </template>
    </v-row>

    <h2 class="text-h6 mt-7 mb-5">Невыход на линию</h2>
    <v-row>
      <v-col cols="12" md="4">
        <v-select v-model="reason" label="Причина" :items="reasons" />
      </v-col>
      <v-col v-if="reason === 'no_driver'" cols="12" md="4">
        <v-select v-model="absentDriver" label="Отсутствующий водитель" :items="drivers"
                  :item-title="driverName" item-value="employee_number" required />
      </v-col>
      <v-col v-if="reason" cols="12" :md="reason === 'no_driver' ? 4 : 8">
        <v-text-field v-model.trim="note" label="Примечание" maxlength="200" />
      </v-col>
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
import { driverName, results } from '@/format'

export default {
  props: { record: Object, absence: Object, drivers: Array, buses: Array, routes: Array },
  emits: ['saved', 'cancel'],
  data() {
    const reasons = [
      { title: 'Неисправность автобуса', value: 'breakdown' },
      { title: 'Отсутствие водителя', value: 'no_driver' }
    ]
    if (!this.absence) reasons.unshift({ title: 'Нет', value: '' })
    return {
      statuses: Object.keys(results).map(value => ({ title: results[value], value })),
      shift: { ...this.record }, reasons, reason: this.absence?.reason || '',
      absentDriver: this.absence?.driver, note: this.absence?.note || '', saving: false, error: ''
    }
  },
  methods: {
    driverName,
    async save() {
      if (this.saving) return
      this.saving = true
      this.error = ''
      if (this.shift.result !== 'operated') {
        this.shift.actual_driver = null
        this.shift.actual_bus = null
      }
      let shiftSaved = false
      try {
        const { data } = await saveRecord('/api/shifts/', this.shift.schedule_id, this.shift)
        // Сохраняем ID перед вторым запросом, чтобы повтор не создал ещё одну смену.
        this.shift.schedule_id = data.schedule_id
        shiftSaved = true
        if (this.reason) {
          await saveRecord('/api/absences/', this.absence?.absence_id, {
            schedule: data.schedule_id, reason: this.reason, note: this.note,
            driver: this.reason === 'no_driver' ? this.absentDriver : null
          })
        }
        this.$emit('saved')
      } catch (error) {
        this.error = (shiftSaved ? 'Смена сохранена. Не удалось записать невыход. ' : '') + errorMessage(error)
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
