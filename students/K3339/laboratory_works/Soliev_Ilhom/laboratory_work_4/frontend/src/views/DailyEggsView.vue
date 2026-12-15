<template>
  <v-container max-width="1000">
    <v-card class="mb-4">
      <v-card-text>
        <v-row dense>
          <v-col cols="12" md="8">
            <v-autocomplete v-model="cageId" :items="cageItems" label="Клетка" hide-details />
          </v-col>
          <v-col cols="12" md="4">
            <v-text-field v-model="date" label="Дата сбора" type="date" :max="maxDate" hide-details />
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-card v-if="cageId">
      <v-card-item
        :title="`Куры в клетке: ${rows.length}`"
        subtitle="Записи, уже внесённые за эту дату, подставлены и будут обновлены"
      />
      <v-progress-linear v-if="loading" indeterminate />
      <v-table>
        <thead>
          <tr>
            <th>Курица</th>
            <th>Порода</th>
            <th style="width: 180px">Яиц за день</th>
            <th>Статус</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in rows" :key="row.chicken.id">
            <td>
              <router-link :to="{ name: 'chicken', params: { id: row.chicken.id } }">#{{ row.chicken.id }}</router-link>
            </td>
            <td>{{ row.chicken.breed.name }}</td>
            <td>
              <v-text-field
                v-model.number="row.eggs"
                type="number"
                min="0"
                density="compact"
                hide-details
                variant="outlined"
              />
            </td>
            <td>
              <v-chip v-if="row.error" size="small" color="error" :title="row.error">Ошибка</v-chip>
              <v-chip v-else-if="row.record" size="small" color="success">Записано: {{ row.record.eggs_count }}</v-chip>
              <v-chip v-else size="small">Нет записи</v-chip>
            </td>
          </tr>
          <tr v-if="!rows.length && !loading">
            <td colspan="4" class="text-medium-emphasis">В клетке сейчас нет кур.</td>
          </tr>
        </tbody>
      </v-table>
      <v-alert v-for="row in rows.filter((r) => r.error)" :key="row.chicken.id" type="error" variant="tonal" class="ma-2">
        Курица #{{ row.chicken.id }}: {{ row.error }}
      </v-alert>
      <v-card-actions>
        <span class="ml-2 text-medium-emphasis">Всего за день: {{ total }}</span>
        <v-spacer />
        <v-btn color="primary" variant="flat" :loading="saving" :disabled="!rows.length" @click="save">
          Сохранить учёт
        </v-btn>
      </v-card-actions>
    </v-card>
    <v-alert v-else type="info" variant="tonal">Выберите клетку, чтобы внести число яиц по её курам.</v-alert>
  </v-container>
</template>

<script>
import { errorText, fetchAll, http } from '@/api/http'
import { notify } from '@/stores/notify'
import { cageLabel, today } from '@/utils/format'

export default {
  name: 'DailyEggsView',
  data() {
    return {
      cages: [],
      cageId: this.$route.query.cage ? Number(this.$route.query.cage) : null,
      date: today(),
      maxDate: today(),
      rows: [],
      loading: false,
      saving: false,
      error: '',
    }
  },
  computed: {
    cageItems() {
      return this.cages
        .filter((cage) => cage.current_chickens.length)
        .map((cage) => ({ value: cage.id, title: `${cageLabel(cage)} — кур: ${cage.current_chickens.length}` }))
    },
    total() {
      return this.rows.reduce((sum, row) => sum + (Number(row.eggs) || 0), 0)
    },
  },
  watch: {
    cageId: 'loadRows',
    date: 'loadRows',
  },
  async mounted() {
    try {
      this.cages = await fetchAll('/api/cages/')
    } catch (error) {
      this.error = errorText(error)
    }
    if (this.cageId) this.loadRows()
  },
  methods: {
    // Куры, сидящие в клетке сейчас, и их записи за выбранную дату.
    async loadRows() {
      if (!this.cageId || !this.date) return
      this.loading = true
      this.error = ''
      try {
        const chickens = await fetchAll('/api/chickens/', { cage: this.cageId, status: 'active' })
        this.rows = await Promise.all(
          chickens.map(async (chicken) => {
            const records = await fetchAll('/api/egg-records/', { chicken: chicken.id })
            const record = records.find((r) => r.production_date === this.date) || null
            return { chicken, record, eggs: record ? record.eggs_count : null, error: '' }
          }),
        )
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.loading = false
      }
    },
    // Новые значения создаются (POST), изменённые — обновляются (PATCH).
    async save() {
      this.saving = true
      let saved = 0
      for (const row of this.rows) {
        row.error = ''
        if (row.eggs === null || row.eggs === '') continue
        if (row.record && row.record.eggs_count === row.eggs) continue
        try {
          const request = row.record
            ? http.patch(`/api/egg-records/${row.record.id}/`, { eggs_count: row.eggs })
            : http.post('/api/egg-records/', {
                chicken: row.chicken.id,
                production_date: this.date,
                eggs_count: row.eggs,
              })
          row.record = (await request).data
          saved += 1
        } catch (error) {
          row.error = errorText(error)
        }
      }
      this.saving = false
      const failed = this.rows.filter((row) => row.error).length
      notify(
        failed ? `Сохранено: ${saved}, с ошибкой: ${failed}` : `Сохранено записей: ${saved}`,
        failed ? 'warning' : 'success',
      )
    },
  },
}
</script>
