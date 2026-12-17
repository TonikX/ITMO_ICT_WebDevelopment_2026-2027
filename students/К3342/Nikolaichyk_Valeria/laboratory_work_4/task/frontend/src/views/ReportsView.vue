<template>
  <v-container class="mt-5">

    <v-btn to="/home" variant="text" color="primary" class="mb-4">
      <v-icon start>mdi-arrow-left</v-icon>
      На главную
    </v-btn>

    <h1 class="mb-5">
      <v-icon color="primary">mdi-chart-bar</v-icon>
      Статистика и отчётность
    </h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-row>

      <v-col
          v-for="report in reports"
          :key="report.id"
          cols="12"
          md="6"
          lg="4"
      >

        <v-card
            class="pa-5"
            height="100%"
            elevation="3"
            :color="selectedReport === report.id ? 'primary' : undefined"
        >

          <v-icon size="40">
            {{ report.icon }}
          </v-icon>

          <h3 class="my-3">{{ report.title }}</h3>

          <p class="mb-4">{{ report.description }}</p>

          <v-btn
              variant="outlined"
              block
              @click="selectReport(report.id)"
          >
            Выбрать отчёт
          </v-btn>

        </v-card>

      </v-col>

    </v-row>

    <v-card v-if="selectedReport" class="pa-5 mt-6" elevation="3">

      <h2 class="mb-5">{{ currentReport.title }}</h2>

      <v-select
          v-if="selectedReport === 3"
          v-model="selectedAnimal"
          :items="animals"
          item-title="name"
          item-value="id"
          label="Выберите животное"
          variant="outlined"
      />

      <v-select
        v-if="selectedReport === 5 || selectedReport === 6"
        v-model="selectedZoo"
          :items="zoos"
          item-title="name"
          item-value="id"
          :label="selectedReport === 5
            ? 'Выберите зоопарк-арендатор'
            : 'Выберите зоопарк-владелец'"
          variant="outlined"
      />

      <v-btn
          color="primary"
          class="mb-5"
          :loading="loading"
          @click="runReport"
      >
        <v-icon start>mdi-chart-box</v-icon>
        Сформировать отчёт
      </v-btn>

      <v-progress-linear
          v-if="loading"
          indeterminate
          color="primary"
          class="mb-4"
      />

      <template v-if="hasResult && !loading">

        <!-- Отчёт №1 -->

        <template v-if="selectedReport === 1">

          <v-alert type="success" variant="tonal" class="mb-4">
            Всего животных: {{ totalAnimals }}
          </v-alert>

          <v-data-table
              :headers="departmentHeaders"
              :items="result"
              no-data-text="Данные отсутствуют"
          />

          <h3 class="my-5">Распределение животных по отделам</h3>

          <div
              v-for="item in result"
              :key="item.id"
              class="mb-4"
          >

            <div class="d-flex justify-space-between mb-2">
              <span>{{ item.name }}</span>
              <strong>{{ item.animal_count }}</strong>
            </div>

            <v-progress-linear
                :model-value="totalAnimals
                    ? item.animal_count / totalAnimals * 100
                    : 0"
                color="primary"
                height="20"
                rounded
            />

          </div>

        </template>

        <!-- Отчёты №2 и №3 -->

        <template v-if="selectedReport === 2 || selectedReport === 3">

          <v-alert type="info" variant="tonal" class="mb-4">
            Найдено животных: {{ result.length }}
          </v-alert>

          <v-data-table
              :headers="animalHeaders"
              :items="result"
              no-data-text="Животные не найдены"
          >

            <template #item.species="{ item }">
              {{ getName(species, item.species) }}
            </template>

            <template #item.department="{ item }">
              {{ getName(departments, item.department) }}
            </template>

            <template #item.habitat="{ item }">
              {{ getName(habitats, item.habitat) }}
            </template>

            <template #item.actions="{ item }">
              <v-btn
                  icon="mdi-eye"
                  color="primary"
                  variant="text"
                  :to="`/animals/${item.id}`"
              />
            </template>

          </v-data-table>

        </template>

        <!-- Отчёт №4 -->

        <template v-if="selectedReport === 4">

          <v-alert type="info" variant="tonal" class="mb-4">
            Свободных вольеров: {{ result.length }}
          </v-alert>

          <v-data-table
              :headers="enclosureHeaders"
              :items="result"
              no-data-text="Свободные вольеры отсутствуют"
          >

            <template #item.building="{ item }">
              {{ getName(buildings, item.building) }}
            </template>

            <template #item.is_communal="{ item }">
              {{ item.is_communal ? 'Да' : 'Нет' }}
            </template>

            <template #item.is_isolated="{ item }">
              {{ item.is_isolated ? 'Да' : 'Нет' }}
            </template>

          </v-data-table>

        </template>

        <!-- Отчёт №5 -->

        <template v-if="selectedReport === 5">

          <v-data-table
              :headers="incomingHeaders"
              :items="result"
              no-data-text="Данные отсутствуют"
          >

            <template #item.total_cost="{ item }">
              {{ formatMoney(item.total_cost) }}
            </template>

          </v-data-table>

        </template>

        <!-- Отчёт №6 -->

        <template v-if="selectedReport === 6">

          <h3 class="mb-5">
            Зоопарк: {{ result.owner_zoo.name }}
          </h3>

          <v-row class="mb-5">

            <v-col cols="12" md="4">
              <v-card color="primary" class="pa-5">
                <p>Количество животных</p>
                <h1>{{ result.total.animal_count }}</h1>
              </v-card>
            </v-col>

            <v-col cols="12" md="4">
              <v-card color="secondary" class="pa-5">
                <p>Количество договоров</p>
                <h1>{{ result.total.lease_count }}</h1>
              </v-card>
            </v-col>

            <v-col cols="12" md="4">
              <v-card color="primary" class="pa-5">
                <p>Общая стоимость аренды</p>
                <h1>{{ formatMoney(result.total.total_cost) }}</h1>
              </v-card>
            </v-col>

          </v-row>

          <h3 class="mb-4">Аренда по категориям животных</h3>

          <v-data-table
              :headers="categoryHeaders"
              :items="result.by_category"
              no-data-text="Данные отсутствуют"
          >

            <template #item.total_cost="{ item }">
              {{ formatMoney(item.total_cost) }}
            </template>

          </v-data-table>

          <v-divider class="my-5"/>

          <h3 class="mb-4">Аренда по зоопаркам-арендаторам</h3>

          <v-data-table
              :headers="renterHeaders"
              :items="result.by_renter"
              no-data-text="Данные отсутствуют"
          >

            <template #item.total_cost="{ item }">
              {{ formatMoney(item.total_cost) }}
            </template>

          </v-data-table>

        </template>

      </template>

    </v-card>

  </v-container>
</template>

<script>
import api from '../api'

export default {
  data() {
    return {
      selectedReport: null,
      selectedAnimal: null,
      selectedZoo: null,

      result: null,
      loading: false,
      error: '',

      animals: [],
      zoos: [],
      departments: [],
      species: [],
      habitats: [],
      buildings: [],

      reports: [
        {
          id: 1,
          title: 'Животные по отделам',
          description: 'Количество животных в каждом отделе зоопарка',
          icon: 'mdi-chart-bar'
        },
        {
          id: 2,
          title: 'Общие вольеры',
          description: 'Список животных, размещённых в общих вольерах',
          icon: 'mdi-paw'
        },
        {
          id: 3,
          title: 'Животные в одном здании',
          description: 'Поиск животных в здании выбранного животного',
          icon: 'mdi-home-group'
        },
        {
          id: 4,
          title: 'Свободные вольеры',
          description: 'Список незанятых вольеров зоопарка',
          icon: 'mdi-home-outline'
        },
        {
          id: 5,
          title: 'Арендованные животные',
          description: 'Количество и стоимость активной аренды по владельцам',
          icon: 'mdi-handshake'
        },
        {
          id: 6,
          title: 'Отчёт по исходящей аренде',
          description: 'Статистика аренды по категориям и зоопаркам',
          icon: 'mdi-finance'
        }
      ],

      departmentHeaders: [
        { title: 'Отдел', key: 'name' },
        { title: 'Количество животных', key: 'animal_count' }
      ],

      animalHeaders: [
        { title: 'Номер', key: 'id' },
        { title: 'Имя', key: 'name' },
        { title: 'Дата рождения', key: 'birth_date' },
        { title: 'Пол', key: 'gender' },
        { title: 'Вид', key: 'species' },
        { title: 'Зона обитания', key: 'habitat' },
        { title: 'Отдел', key: 'department' },
        { title: 'Просмотр', key: 'actions', sortable: false }
      ],

      enclosureHeaders: [
        { title: 'Номер', key: 'id' },
        { title: 'Вольер', key: 'name' },
        { title: 'Здание', key: 'building' },
        { title: 'Общий', key: 'is_communal' },
        { title: 'Изолированный', key: 'is_isolated' }
      ],

      incomingHeaders: [
        { title: 'Зоопарк-владелец', key: 'owner_zoo__name' },
        { title: 'Количество животных', key: 'animal_count' },
        { title: 'Количество договоров', key: 'lease_count' },
        { title: 'Общая стоимость', key: 'total_cost' }
      ],

      categoryHeaders: [
        { title: 'Категория', key: 'animal__species__category' },
        { title: 'Количество животных', key: 'animal_count' },
        { title: 'Количество договоров', key: 'lease_count' },
        { title: 'Общая стоимость', key: 'total_cost' }
      ],

      renterHeaders: [
        { title: 'Зоопарк-арендатор', key: 'renter_zoo__name' },
        { title: 'Количество животных', key: 'animal_count' },
        { title: 'Количество договоров', key: 'lease_count' },
        { title: 'Общая стоимость', key: 'total_cost' }
      ]
    }
  },

  computed: {
    currentReport() {
      return this.reports.find(
          item => item.id === this.selectedReport
      )
    },

    hasResult() {
      return this.result !== null
    },

    totalAnimals() {
      if (!Array.isArray(this.result)) {
        return 0
      }

      return this.result.reduce(
          (sum, item) => sum + Number(item.animal_count || 0),
          0
      )
    }
  },

  watch: {
    selectedAnimal() {
      this.result = null
    },

    selectedZoo() {
      this.result = null
    }
  },

  methods: {
    getName(items, id) {
      return items.find(item => item.id === id)?.name || '—'
    },

    formatMoney(value) {
      return Number(value || 0).toLocaleString('ru-RU', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
      })
    },

    async getList(url) {
      const response = await api.get(url)
      return response.data.results || response.data
    },

    async loadReferences() {
      try {
        const [
          animals,
          zoos,
          departments,
          species,
          habitats,
          buildings
        ] = await Promise.all([
          this.getList('/api/animals/'),
          this.getList('/api/zoos/'),
          this.getList('/api/departments/'),
          this.getList('/api/species/'),
          this.getList('/api/habitat-zones/'),
          this.getList('/api/buildings/')
        ])

        this.animals = animals
        this.zoos = zoos
        this.departments = departments
        this.species = species
        this.habitats = habitats
        this.buildings = buildings

      } catch (e) {
        this.error = 'Не удалось загрузить справочники'
        console.error(e)
      }
    },

    selectReport(id) {
      if (this.loading) return

      this.selectedReport = id
      this.result = null
      this.error = ''
    },

    async runReport() {
      this.error = ''
      this.result = null

      let url = ''

      switch (this.selectedReport) {
        case 1:
          url = '/api/reports/department-counts/'
          break

        case 2:
          url = '/api/reports/communal-animals/'
          break

        case 3:
          if (!this.selectedAnimal) {
            this.error = 'Выберите животное'
            return
          }

          url = `/api/reports/same-building/${this.selectedAnimal}/`
          break

        case 4:
          url = '/api/reports/empty-enclosures/'
          break

        case 5:
          if (!this.selectedZoo) {
            this.error = 'Выберите зоопарк-арендатор'
            return
          }

          url = `/api/reports/leasing-zoos/?renter_zoo=${this.selectedZoo}`
          break

        case 6:
          if (!this.selectedZoo) {
            this.error = 'Выберите зоопарк'
            return
          }

          url = `/api/reports/outgoing-leases/${this.selectedZoo}/`
          break
      }

      this.loading = true

      try {
        const response = await api.get(url)
        this.result = response.data

      } catch (e) {
        this.error = 'Не удалось сформировать отчёт'
        console.error(e)
      } finally {
        this.loading = false
      }
    }
  },

  mounted() {
    this.loadReferences()
  }
}
</script>