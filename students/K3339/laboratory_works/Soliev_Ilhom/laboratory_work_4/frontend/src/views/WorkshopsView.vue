<template>
  <v-container fluid>
    <div class="d-flex align-center mb-4 ga-2 flex-wrap">
      <div class="text-medium-emphasis">
        Цехов: {{ workshops.length }} · клеток: {{ cages.length }} · кур в клетках: {{ totalChickens }}
      </div>
      <v-spacer />
      <v-btn prepend-icon="mdi-plus" color="primary" @click="openWorkshop()">Цех</v-btn>
      <v-btn prepend-icon="mdi-plus" variant="tonal" :disabled="!workshops.length" @click="openCage()">
        Клетка
      </v-btn>
    </div>

    <v-progress-linear v-if="loading" indeterminate class="mb-4" />
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-row>
      <v-col v-for="workshop in workshops" :key="workshop.id" cols="12" lg="6">
        <v-card>
          <v-card-item prepend-icon="mdi-warehouse">
            <v-card-title>Цех {{ workshop.workshop_number }} {{ workshop.name ? `· ${workshop.name}` : '' }}</v-card-title>
            <v-card-subtitle>
              Клеток {{ cagesOf(workshop).length }} из {{ workshop.capacity_cages }} ·
              кур {{ chickensIn(workshop) }}
            </v-card-subtitle>
            <template #append>
              <v-btn icon="mdi-pencil" variant="text" title="Изменить цех" @click="openWorkshop(workshop)" />
              <v-btn
                icon="mdi-plus-box-outline"
                variant="text"
                title="Добавить клетку"
                @click="openCage(null, workshop)"
              />
            </template>
          </v-card-item>
          <v-table density="compact">
            <thead>
              <tr>
                <th>Ряд</th>
                <th>Клетка</th>
                <th>Заполненность</th>
                <th class="text-right"></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="cage in cagesOf(workshop)" :key="cage.id">
                <td>{{ cage.row_number }}</td>
                <td>{{ cage.cage_number }}</td>
                <td style="min-width: 180px">
                  <v-progress-linear
                    :model-value="(cage.current_chickens.length / cage.capacity_chickens) * 100"
                    :color="occupancyColor(cage)"
                    height="18"
                    rounded
                  >
                    <small>{{ cage.current_chickens.length }} / {{ cage.capacity_chickens }}</small>
                  </v-progress-linear>
                </td>
                <td class="text-right">
                  <v-btn
                    icon="mdi-bird"
                    size="small"
                    variant="text"
                    title="Куры в клетке"
                    :to="{ name: 'chickens', query: { cage: cage.id } }"
                  />
                  <v-btn icon="mdi-pencil" size="small" variant="text" title="Изменить" @click="openCage(cage)" />
                </td>
              </tr>
              <tr v-if="!cagesOf(workshop).length">
                <td colspan="4" class="text-medium-emphasis">В цехе пока нет клеток.</td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>
    </v-row>

    <form-dialog
      v-model="workshopDialog.open"
      :title="workshopDialog.form.id ? 'Изменить цех' : 'Новый цех'"
      :loading="workshopDialog.loading"
      :error="workshopDialog.error"
      @save="saveWorkshop"
    >
      <v-text-field
        v-model.number="workshopDialog.form.workshop_number"
        label="Номер цеха"
        type="number"
        :rules="[rules.required, rules.positive]"
      />
      <v-text-field v-model="workshopDialog.form.name" label="Название" />
      <v-text-field
        v-model.number="workshopDialog.form.capacity_cages"
        label="Вместимость, клеток"
        type="number"
        :rules="[rules.required, rules.positive]"
      />
    </form-dialog>

    <form-dialog
      v-model="cageDialog.open"
      :title="cageDialog.form.id ? 'Изменить клетку' : 'Новая клетка'"
      :loading="cageDialog.loading"
      :error="cageDialog.error"
      @save="saveCage"
    >
      <v-select
        v-model="cageDialog.form.workshop"
        :items="workshopItems"
        label="Цех"
        :rules="[rules.required]"
      />
      <v-text-field
        v-model.number="cageDialog.form.row_number"
        label="Ряд"
        type="number"
        :rules="[rules.required, rules.positive]"
      />
      <v-text-field
        v-model.number="cageDialog.form.cage_number"
        label="Номер клетки"
        type="number"
        :rules="[rules.required, rules.positive]"
      />
      <v-text-field
        v-model.number="cageDialog.form.capacity_chickens"
        label="Вместимость, кур"
        type="number"
        :rules="[rules.required, rules.positive]"
      />
    </form-dialog>
  </v-container>
</template>

<script>
import { errorText, fetchAll, http } from '@/api/http'
import FormDialog from '@/components/FormDialog.vue'
import { dialogState, openDialog, rules, submitDialog } from '@/utils/forms'

export default {
  name: 'WorkshopsView',
  components: { FormDialog },
  data() {
    return {
      workshops: [],
      cages: [],
      loading: false,
      error: '',
      rules,
      workshopDialog: dialogState({ workshop_number: null, name: '', capacity_cages: null }),
      cageDialog: dialogState({ workshop: null, row_number: null, cage_number: null, capacity_chickens: null }),
    }
  },
  computed: {
    workshopItems() {
      return this.workshops.map((w) => ({ value: w.id, title: `Цех ${w.workshop_number} ${w.name}` }))
    },
    totalChickens() {
      return this.cages.reduce((sum, cage) => sum + cage.current_chickens.length, 0)
    },
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      this.loading = true
      this.error = ''
      try {
        ;[this.workshops, this.cages] = await Promise.all([fetchAll('/api/workshops/'), fetchAll('/api/cages/')])
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.loading = false
      }
    },
    cagesOf(workshop) {
      return this.cages
        .filter((cage) => cage.workshop === workshop.id)
        .sort((a, b) => a.row_number - b.row_number || a.cage_number - b.cage_number)
    },
    chickensIn(workshop) {
      return this.cagesOf(workshop).reduce((sum, cage) => sum + cage.current_chickens.length, 0)
    },
    occupancyColor(cage) {
      const ratio = cage.current_chickens.length / cage.capacity_chickens
      return ratio >= 1 ? 'error' : ratio >= 0.75 ? 'warning' : 'success'
    },
    openWorkshop(workshop) {
      openDialog(this.workshopDialog, workshop ? { ...workshop } : {})
    },
    openCage(cage, workshop) {
      openDialog(this.cageDialog, cage ? { ...cage } : { workshop: workshop?.id ?? this.workshops[0]?.id })
    },
    async saveWorkshop() {
      const ok = await submitDialog(
        this.workshopDialog,
        ({ id, workshop_number, name, capacity_cages }) => {
          const payload = { workshop_number, name, capacity_cages }
          return id ? http.patch(`/api/workshops/${id}/`, payload) : http.post('/api/workshops/', payload)
        },
        'Цех сохранён.',
      )
      if (ok) this.load()
    },
    async saveCage() {
      const ok = await submitDialog(
        this.cageDialog,
        ({ id, workshop, row_number, cage_number, capacity_chickens }) => {
          const payload = { workshop, row_number, cage_number, capacity_chickens }
          return id ? http.patch(`/api/cages/${id}/`, payload) : http.post('/api/cages/', payload)
        },
        'Клетка сохранена.',
      )
      if (ok) this.load()
    },
  },
}
</script>
