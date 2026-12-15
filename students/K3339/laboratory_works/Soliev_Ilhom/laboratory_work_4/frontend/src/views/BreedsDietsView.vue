<template>
  <v-container fluid>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>
    <v-card>
      <v-tabs v-model="tab" color="primary">
        <v-tab value="rations">Рационы по сезонам</v-tab>
        <v-tab value="breeds">Породы</v-tab>
        <v-tab value="diets">Диеты</v-tab>
      </v-tabs>
      <v-divider />

      <v-window v-model="tab">
        <v-window-item value="rations">
          <v-card-text class="text-medium-emphasis">
            Для каждой породы в каждом сезоне выбирается одна диета. Изменение сохраняется сразу.
          </v-card-text>
          <v-table>
            <thead>
              <tr>
                <th>Порода</th>
                <th v-for="season in SEASONS" :key="season.value">{{ season.title }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="breed in breeds" :key="breed.id">
                <td class="font-weight-medium">{{ breed.name }}</td>
                <td v-for="season in SEASONS" :key="season.value" style="min-width: 170px">
                  <v-select
                    :model-value="ration(breed.id, season.value)?.diet ?? null"
                    :items="dietItems"
                    density="compact"
                    variant="outlined"
                    hide-details
                    placeholder="не задана"
                    :loading="savingCell === `${breed.id}-${season.value}`"
                    @update:model-value="setRation(breed.id, season.value, $event)"
                  />
                </td>
              </tr>
            </tbody>
          </v-table>
        </v-window-item>

        <v-window-item value="breeds">
          <div class="d-flex pa-4">
            <v-spacer />
            <v-btn color="primary" prepend-icon="mdi-plus" @click="openDialog(breedDialog)">Порода</v-btn>
          </div>
          <v-data-table :headers="breedHeaders" :items="breeds" items-per-page="25">
            <template #item.average_weight_grams="{ item }">{{ formatNumber(item.average_weight_grams) }} г</template>
            <template #item.actions="{ item }">
              <v-btn icon="mdi-pencil" size="small" variant="text" @click="openDialog(breedDialog, item)" />
              <v-btn
                icon="mdi-bird"
                size="small"
                variant="text"
                title="Куры породы"
                :to="{ name: 'chickens', query: { breed: item.id } }"
              />
            </template>
          </v-data-table>
        </v-window-item>

        <v-window-item value="diets">
          <div class="d-flex pa-4">
            <v-spacer />
            <v-btn color="primary" prepend-icon="mdi-plus" @click="openDialog(dietDialog)">Диета</v-btn>
          </div>
          <v-data-table :headers="dietHeaders" :items="diets" items-per-page="25">
            <template #item.daily_cost_per_chicken="{ item }">{{ formatNumber(item.daily_cost_per_chicken, 2) }} ₽</template>
            <template #item.actions="{ item }">
              <v-btn icon="mdi-pencil" size="small" variant="text" @click="openDialog(dietDialog, item)" />
            </template>
          </v-data-table>
        </v-window-item>
      </v-window>
    </v-card>

    <form-dialog
      v-model="breedDialog.open"
      :title="breedDialog.form.id ? 'Изменить породу' : 'Новая порода'"
      :loading="breedDialog.loading"
      :error="breedDialog.error"
      @save="saveBreed"
    >
      <v-text-field v-model="breedDialog.form.name" label="Название" :rules="[rules.required]" />
      <v-text-field
        v-model.number="breedDialog.form.average_eggs_per_month"
        label="Средняя яйценоскость, яиц в месяц"
        type="number"
        :rules="[rules.required, rules.nonNegative]"
      />
      <v-text-field
        v-model="breedDialog.form.average_weight_grams"
        label="Средний вес, г"
        type="number"
        :rules="[rules.required, rules.nonNegative]"
      />
    </form-dialog>

    <form-dialog
      v-model="dietDialog.open"
      :title="dietDialog.form.id ? 'Изменить диету' : 'Новая диета'"
      :loading="dietDialog.loading"
      :error="dietDialog.error"
      @save="saveDiet"
    >
      <v-text-field v-model="dietDialog.form.diet_number" label="Номер диеты" :rules="[rules.required]" />
      <v-textarea v-model="dietDialog.form.content" label="Состав" rows="3" :rules="[rules.required]" />
      <v-text-field
        v-model="dietDialog.form.daily_cost_per_chicken"
        label="Стоимость в день на курицу, ₽"
        type="number"
        :rules="[rules.required, rules.nonNegative]"
      />
    </form-dialog>
  </v-container>
</template>

<script>
import { errorText, fetchAll, http } from '@/api/http'
import FormDialog from '@/components/FormDialog.vue'
import { notify } from '@/stores/notify'
import { formatNumber, SEASONS } from '@/utils/format'
import { dialogState, openDialog, rules, submitDialog } from '@/utils/forms'

export default {
  name: 'BreedsDietsView',
  components: { FormDialog },
  data() {
    return {
      tab: 'rations',
      breeds: [],
      diets: [],
      rations: [],
      savingCell: '',
      error: '',
      rules,
      SEASONS,
      breedHeaders: [
        { title: 'Порода', key: 'name' },
        { title: 'Яиц в месяц (норма)', key: 'average_eggs_per_month', align: 'end' },
        { title: 'Средний вес', key: 'average_weight_grams', align: 'end' },
        { title: '', key: 'actions', sortable: false, align: 'end' },
      ],
      dietHeaders: [
        { title: 'Номер', key: 'diet_number' },
        { title: 'Состав', key: 'content', sortable: false },
        { title: 'Стоимость в день', key: 'daily_cost_per_chicken', align: 'end' },
        { title: '', key: 'actions', sortable: false, align: 'end' },
      ],
      breedDialog: dialogState({ name: '', average_eggs_per_month: null, average_weight_grams: '' }),
      dietDialog: dialogState({ diet_number: '', content: '', daily_cost_per_chicken: '' }),
    }
  },
  computed: {
    dietItems() {
      return this.diets.map((d) => ({ value: d.id, title: `№ ${d.diet_number}` }))
    },
  },
  mounted() {
    this.load()
  },
  methods: {
    formatNumber,
    openDialog,
    async load() {
      this.error = ''
      try {
        ;[this.breeds, this.diets, this.rations] = await Promise.all([
          fetchAll('/api/breeds/'),
          fetchAll('/api/diets/'),
          fetchAll('/api/breed-season-diets/'),
        ])
      } catch (error) {
        this.error = errorText(error)
      }
    },
    ration(breedId, season) {
      return this.rations.find((r) => r.breed === breedId && r.season === season)
    },
    // Пустое значение удаляет рацион, новое создаётся (POST), существующее меняется (PATCH).
    async setRation(breed, season, diet) {
      const existing = this.ration(breed, season)
      this.savingCell = `${breed}-${season}`
      try {
        if (!diet && existing) {
          await http.delete(`/api/breed-season-diets/${existing.id}/`)
        } else if (existing) {
          await http.patch(`/api/breed-season-diets/${existing.id}/`, { diet })
        } else if (diet) {
          await http.post('/api/breed-season-diets/', { breed, season, diet })
        }
        this.rations = await fetchAll('/api/breed-season-diets/')
        notify('Рацион сохранён.')
      } catch (error) {
        notify(errorText(error), 'error')
      } finally {
        this.savingCell = ''
      }
    },
    async saveBreed() {
      const ok = await submitDialog(
        this.breedDialog,
        ({ id, ...form }) => (id ? http.patch(`/api/breeds/${id}/`, form) : http.post('/api/breeds/', form)),
        'Порода сохранена.',
      )
      if (ok) this.load()
    },
    async saveDiet() {
      const ok = await submitDialog(
        this.dietDialog,
        ({ id, ...form }) => (id ? http.patch(`/api/diets/${id}/`, form) : http.post('/api/diets/', form)),
        'Диета сохранена.',
      )
      if (ok) this.load()
    },
  },
}
</script>
