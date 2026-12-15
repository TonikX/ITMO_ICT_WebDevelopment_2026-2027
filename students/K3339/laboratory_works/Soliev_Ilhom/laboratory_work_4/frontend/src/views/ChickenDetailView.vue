<template>
  <v-container max-width="1200">
    <v-btn variant="text" prepend-icon="mdi-arrow-left" class="mb-2" :to="{ name: 'chickens' }">К списку кур</v-btn>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-card v-if="chicken" class="mb-6">
      <v-card-item prepend-icon="mdi-bird">
        <v-card-title>Курица #{{ chicken.id }} · {{ chicken.breed.name }}</v-card-title>
        <v-card-subtitle>
          <v-chip v-if="chicken.removed_at" size="small" color="grey">
            Выбыла {{ formatDate(chicken.removed_at) }}: {{ label(REMOVAL_REASONS, chicken.removal_reason) }}
          </v-chip>
          <v-chip v-else size="small" color="success">В учёте</v-chip>
        </v-card-subtitle>
      </v-card-item>
      <v-card-text>
        <v-row>
          <v-col cols="6" md="3"><div class="text-caption">Дата рождения</div>{{ formatDate(chicken.birth_date) }}</v-col>
          <v-col cols="6" md="3"><div class="text-caption">Прибыла</div>{{ formatDate(chicken.arrived_at) }}</v-col>
          <v-col cols="6" md="3">
            <div class="text-caption">Клетка сейчас</div>{{ cageLabel(chicken.current_assignment?.cage) }}
          </v-col>
          <v-col cols="6" md="3">
            <div class="text-caption">Последний вес</div>
            {{ chicken.latest_weight_grams ? `${formatNumber(chicken.latest_weight_grams)} г` : '—' }}
          </v-col>
          <v-col cols="6" md="3">
            <div class="text-caption">Яиц всего</div>{{ formatNumber(totalEggs) }}
          </v-col>
          <v-col cols="6" md="3">
            <div class="text-caption">Норма породы</div>
            {{ chicken.breed.average_eggs_per_month }} яиц/мес, {{ formatNumber(chicken.breed.average_weight_grams) }} г
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>

    <v-row>
      <v-col cols="12" md="6">
        <v-card>
          <v-card-item title="Взвешивания">
            <template #append>
              <v-btn
                v-if="active"
                size="small"
                color="primary"
                prepend-icon="mdi-plus"
                @click="openDialog(weightDialog)"
              >
                Вес
              </v-btn>
            </template>
          </v-card-item>
          <v-sparkline
            v-if="weights.length > 1"
            :model-value="chronological(weights, 'measured_at').map((w) => Number(w.weight_grams))"
            color="primary"
            line-width="2"
            padding="12"
            height="60"
            smooth
          />
          <v-data-table
            :headers="weightHeaders"
            :items="weights"
            density="compact"
            items-per-page="10"
            :sort-by="[{ key: 'measured_at', order: 'desc' }]"
          >
            <template #item.measured_at="{ item }">{{ formatDate(item.measured_at) }}</template>
            <template #item.weight_grams="{ item }">{{ formatNumber(item.weight_grams) }} г</template>
          </v-data-table>
        </v-card>
      </v-col>
      <v-col cols="12" md="6">
        <v-card>
          <v-card-item title="Яйценоскость">
            <template #append>
              <v-btn v-if="active" size="small" color="primary" prepend-icon="mdi-plus" @click="openDialog(eggDialog)">
                Яйца
              </v-btn>
            </template>
          </v-card-item>
          <v-data-table
            :headers="eggHeaders"
            :items="eggs"
            density="compact"
            items-per-page="10"
            :sort-by="[{ key: 'production_date', order: 'desc' }]"
          >
            <template #item.production_date="{ item }">{{ formatDate(item.production_date) }}</template>
          </v-data-table>
        </v-card>
      </v-col>
      <v-col cols="12">
        <v-card title="История клеток">
          <v-table density="compact">
            <thead>
              <tr><th>Клетка</th><th>С</th><th>По</th></tr>
            </thead>
            <tbody>
              <tr v-for="row in chronological(assignments, 'valid_from').reverse()" :key="row.id">
                <td>{{ cageLabel(cagesById[row.cage]) }}</td>
                <td>{{ formatDate(row.valid_from) }}</td>
                <td>{{ row.valid_to ? formatDate(row.valid_to) : 'по настоящее время' }}</td>
              </tr>
              <tr v-if="!assignments.length"><td colspan="3" class="text-medium-emphasis">Курица ещё не сидела в клетке.</td></tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>
    </v-row>

    <form-dialog
      v-model="weightDialog.open"
      title="Новое взвешивание"
      :loading="weightDialog.loading"
      :error="weightDialog.error"
      @save="saveWeight"
    >
      <v-text-field v-model="weightDialog.form.measured_at" label="Дата" type="date" :rules="[rules.required]" />
      <v-text-field
        v-model="weightDialog.form.weight_grams"
        label="Вес, г"
        type="number"
        :rules="[rules.required, rules.nonNegative]"
      />
    </form-dialog>

    <form-dialog
      v-model="eggDialog.open"
      title="Запись о яйцах"
      :loading="eggDialog.loading"
      :error="eggDialog.error"
      @save="saveEggs"
    >
      <v-text-field v-model="eggDialog.form.production_date" label="Дата" type="date" :rules="[rules.required]" />
      <v-text-field
        v-model.number="eggDialog.form.eggs_count"
        label="Число яиц"
        type="number"
        :rules="[rules.required, rules.nonNegative]"
      />
    </form-dialog>
  </v-container>
</template>

<script>
import { errorText, fetchAll, http } from '@/api/http'
import FormDialog from '@/components/FormDialog.vue'
import { cageLabel, formatDate, formatNumber, label, REMOVAL_REASONS, today } from '@/utils/format'
import { dialogState, openDialog, rules, submitDialog } from '@/utils/forms'

export default {
  name: 'ChickenDetailView',
  components: { FormDialog },
  props: { id: { type: String, required: true } },
  data() {
    return {
      chicken: null,
      weights: [],
      eggs: [],
      assignments: [],
      cagesById: {},
      error: '',
      rules,
      REMOVAL_REASONS,
      weightHeaders: [
        { title: 'Дата', key: 'measured_at' },
        { title: 'Вес', key: 'weight_grams', align: 'end' },
      ],
      eggHeaders: [
        { title: 'Дата', key: 'production_date' },
        { title: 'Яиц', key: 'eggs_count', align: 'end' },
      ],
      weightDialog: dialogState({ measured_at: today(), weight_grams: '' }),
      eggDialog: dialogState({ production_date: today(), eggs_count: 1 }),
    }
  },
  computed: {
    active() {
      return this.chicken && !this.chicken.removed_at
    },
    totalEggs() {
      return this.eggs.reduce((sum, row) => sum + row.eggs_count, 0)
    },
  },
  watch: {
    id: 'load',
  },
  mounted() {
    this.load()
  },
  methods: {
    cageLabel,
    formatDate,
    formatNumber,
    label,
    openDialog,
    chronological(rows, key) {
      return [...rows].sort((a, b) => a[key].localeCompare(b[key]))
    },
    async load() {
      this.error = ''
      try {
        const params = { chicken: this.id }
        const [chicken, weights, eggs, assignments, cages] = await Promise.all([
          http.get(`/api/chickens/${this.id}/`).then((r) => r.data),
          fetchAll('/api/weights/', params),
          fetchAll('/api/egg-records/', params),
          fetchAll('/api/chicken-cage-assignments/', params),
          fetchAll('/api/cages/'),
        ])
        Object.assign(this, { chicken, weights, eggs, assignments })
        this.cagesById = Object.fromEntries(cages.map((cage) => [cage.id, cage]))
      } catch (error) {
        this.error = errorText(error)
      }
    },
    async saveWeight() {
      const ok = await submitDialog(
        this.weightDialog,
        (form) => http.post('/api/weights/', { ...form, chicken: this.chicken.id }),
        'Взвешивание добавлено.',
      )
      if (ok) this.load()
    },
    async saveEggs() {
      const ok = await submitDialog(
        this.eggDialog,
        (form) => http.post('/api/egg-records/', { ...form, chicken: this.chicken.id }),
        'Запись о яйцах добавлена.',
      )
      if (ok) this.load()
    },
  },
}
</script>
