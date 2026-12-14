<script>
import { VChip, VDataTable, VSelect } from 'vuetify/components'
import { api, apiError, tokenConfig } from '../api.js'
import LibraryPage from '../components/LibraryPage.vue'
import { formatDate, roomLabel } from '../libraryPage.js'

const monthName = new Intl.DateTimeFormat('ru-RU', { month: 'long', timeZone: 'UTC' })
const monthOptions = Array.from({ length: 12 }, (_, index) => {
  const name = monthName.format(new Date(Date.UTC(2000, index, 1)))
  return { title: name[0].toLocaleUpperCase('ru') + name.slice(1), value: index + 1 }
})

function previousMonth() {
  const parts = new Intl.DateTimeFormat('ru-RU', {
    year: 'numeric', month: 'numeric', timeZone: 'Europe/Moscow',
  }).formatToParts(new Date())
  const month = Number(parts.find(({ type }) => type === 'month').value)
  const year = Number(parts.find(({ type }) => type === 'year').value)
  return month === 1 ? { month: 12, year: year - 1 } : { month: month - 1, year }
}

export default {
  components: { LibraryPage, VChip, VDataTable, VSelect },
  data() {
    return {
      ...previousMonth(),
      monthOptions, report: null, roomId: 'all', loading: false, error: '',
      dailyHeaders: [
        { title: 'Дата', key: 'date' }, { title: 'Экземпляры', key: 'copies' },
        { title: 'Читатели', key: 'readers' },
      ],
      registrationHeaders: [
        { title: 'Зал', key: 'roomName' }, { title: 'Записавшиеся читатели', key: 'readers' },
      ],
    }
  },
  computed: {
    period() {
      const month = this.monthOptions.find(({ value }) => value === this.report.month)
      return month.title + ' ' + this.report.year
    },
    lastDay() {
      return this.report.days.at(-1)
    },
    roomChoices() {
      return [{ id: 'all', title: 'Вся библиотека' }, ...this.report.rooms.map((room) => ({
        id: room.id, title: roomLabel(room),
      }))]
    },
    dailyRows() {
      if (this.roomId === 'all') return this.report.days
      return this.report.days.map((day) => ({
        date: day.date, complete: day.complete, ...day.rooms.find(({ room_id }) => room_id === this.roomId),
      }))
    },
    registrations() {
      const roomMap = new Map(this.report.rooms.map((room) => [room.id, roomLabel(room)]))
      return this.report.registrations.rooms.map((row) => ({ ...row, roomName: roomMap.get(row.room_id) }))
    },
  },
  mounted() {
    this.loadReport()
  },
  methods: {
    formatDate,
    async loadReport() {
      if (this.loading) return
      this.loading = true
      this.error = ''
      this.report = null
      try {
        const { data } = await api.get('/api/reports/monthly/', {
          ...tokenConfig(), params: { month: this.month, year: this.year },
        })
        this.roomId = 'all'
        this.report = data
      } catch (error) {
        this.error = apiError(error)
      } finally {
        this.loading = false
      }
    },
  },
}
</script>

<template>
  <library-page title="Отчёты">
    <v-form class="catalog-filters report-form" novalidate @submit.prevent="loadReport">
      <v-select v-model="month" :items="monthOptions" label="Месяц"
        :menu-props="{ maxHeight: 480 }" :list-props="{ density: 'compact' }"
        variant="outlined" density="comfortable" hide-details :disabled="loading" />
      <v-text-field v-model="year" type="number" label="Год" min="1" max="9998"
        variant="outlined" density="comfortable" hide-details :disabled="loading" />
      <v-btn class="action" color="primary" type="submit" :loading="loading" :disabled="loading">
        Сформировать отчёт
      </v-btn>
    </v-form>

    <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка отчёта" />
    <v-alert v-else-if="error" type="error" variant="tonal" role="alert">{{ error }}</v-alert>

    <template v-else-if="report">
      <h2 class="catalog-subhead mt-5 mb-4">Сводка по библиотеке · {{ period }}</h2>
      <p v-if="lastDay" class="report-muted mb-3">
        Данные фонда и читателей на {{ formatDate(lastDay.date) }}{{ lastDay.complete ? '' : ' (день не завершён)' }}
      </p>
      <v-row class="mb-6">
        <v-col cols="12" sm="4">
          <v-card class="panel pa-4 h-100" rounded="lg">
            <h3 class="catalog-subhead">Экземпляры в фонде</h3>
            <p class="report-value">{{ lastDay?.copies ?? '—' }}</p>
          </v-card>
        </v-col>
        <v-col cols="12" sm="4">
          <v-card class="panel pa-4 h-100" rounded="lg">
            <h3 class="catalog-subhead">Зарегистрированные читатели</h3>
            <p class="report-value">{{ lastDay?.readers ?? '—' }}</p>
          </v-card>
        </v-col>
        <v-col cols="12" sm="4">
          <v-card class="panel pa-4 h-100" rounded="lg">
            <h3 class="catalog-subhead">Записались за месяц</h3>
            <p class="report-value">{{ report.registrations.total }}</p>
          </v-card>
        </v-col>
      </v-row>

      <h2 class="catalog-subhead mb-3">Ежедневные показатели</h2>
      <div class="catalog-filters">
        <v-select v-model="roomId" :items="roomChoices" item-value="id" label="Показатели по залу"
          class="catalog-search" variant="outlined" density="comfortable" hide-details />
      </div>
      <v-data-table :headers="dailyHeaders" :items="dailyRows" item-value="date"
        class="catalog-table rounded-lg" :items-per-page="10" no-data-text="За выбранный период данных нет."
        aria-label="Ежедневные показатели">
        <template #item.date="{ item }">
          {{ formatDate(item.date) }}
          <v-chip v-if="!item.complete" class="ml-2" size="small" color="warning">Текущий день</v-chip>
        </template>
      </v-data-table>

      <h2 class="catalog-subhead mt-7 mb-2">Запись читателей по залам</h2>
      <p class="report-muted mb-3">
        Переводы между залами не считаются записью. Если читатель записался в разные залы за месяц,
        он учитывается в каждом из них и один раз в итоге по библиотеке.
      </p>
      <v-data-table :headers="registrationHeaders" :items="registrations" item-value="room_id"
        class="catalog-table rounded-lg" :items-per-page="10" no-data-text="Нет читальных залов."
        aria-label="Записи по залам" />
    </template>
  </library-page>
</template>

<style scoped>
.report-form { align-items: center; }
.report-form > .v-input { max-width: 210px; }
.report-muted { color: var(--muted); }
.report-value { margin-top: 6px; color: var(--ink); font-size: 1.8rem; font-weight: 730; line-height: 1.2; }
</style>
