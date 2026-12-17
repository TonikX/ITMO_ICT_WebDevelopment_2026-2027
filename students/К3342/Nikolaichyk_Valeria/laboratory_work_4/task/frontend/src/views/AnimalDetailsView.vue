<template>
  <v-container class="mt-5">

    <v-btn to="/animals" variant="text" color="primary" class="mb-4">
      <v-icon start>mdi-arrow-left</v-icon>
      К списку животных
    </v-btn>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-progress-linear
        v-if="loading"
        indeterminate
        color="primary"
    />

    <template v-if="animal">

      <v-card color="primary" class="pa-6 mb-5">
        <v-icon size="55">mdi-paw</v-icon>
        <h1 class="mt-3">{{ animal.name }}</h1>
        <p>Животное №{{ animal.id }}</p>
      </v-card>

      <v-card class="pa-5 mb-5">
        <h2 class="mb-4">Основная информация</h2>

        <v-list>
          <v-list-item title="Имя" :subtitle="animal.name"/>
          <v-list-item title="Дата рождения" :subtitle="animal.birth_date"/>
          <v-list-item title="Пол" :subtitle="animal.gender"/>
          <v-list-item title="Вид" :subtitle="species?.name"/>
          <v-list-item title="Категория" :subtitle="species?.category"/>
          <v-list-item title="Зона обитания" :subtitle="habitat?.name"/>
          <v-list-item title="Отдел" :subtitle="department?.name"/>
        </v-list>
      </v-card>

      <v-card v-if="bird" class="pa-5 mb-5">
        <h2 class="mb-4">
          <v-icon color="primary">mdi-bird</v-icon>
          Сведения о зимовке
        </h2>

        <p>Код места зимовки: {{ bird.wintering_code || '—' }}</p>
        <p>Страна: {{ bird.wintering_country || '—' }}</p>
        <p>Дата улёта: {{ bird.departure_date || '—' }}</p>
        <p>Дата прилёта: {{ bird.arrival_date || '—' }}</p>
      </v-card>

      <v-card v-if="reptile" class="pa-5 mb-5">
        <h2 class="mb-4">
          <v-icon color="primary">mdi-thermometer</v-icon>
          Сведения о рептилии
        </h2>

        <p>Нормальная температура: {{ reptile.normal_temperature }} °C</p>
        <p>Начало спячки: {{ reptile.hibernation_start || '—' }}</p>
        <p>Окончание спячки: {{ reptile.hibernation_end || '—' }}</p>
      </v-card>
      <AnimalProfileEditor
            :animal-id="animal.id"
            :category="species?.category || ''"
            :bird="bird || null"
            :reptile="reptile || null"
            @updated="loadData"
        />
      <v-card class="pa-5 mb-5">
        <h2 class="mb-4">
          <v-icon color="primary">mdi-food-apple</v-icon>
          История кормления
        </h2>

        <v-table>
          <thead>
          <tr>
            <th>Рацион</th>
            <th>Дата начала</th>
            <th>Дата окончания</th>
          </tr>
          </thead>

          <tbody>
          <tr v-for="item in animalDiets" :key="item.id">
            <td>{{ getName(diets, item.diet) }}</td>
            <td>{{ item.start_date }}</td>
            <td>{{ item.end_date || 'Не указана' }}</td>
          </tr>
          </tbody>
        </v-table>

        <p v-if="!animalDiets.length" class="text-grey mt-3">
          Рационы не назначены
        </p>
      </v-card>

      <v-card class="pa-5 mb-5">
        <h2 class="mb-4">
          <v-icon color="primary">mdi-home-group</v-icon>
          История размещения
        </h2>

        <v-table>
          <thead>
          <tr>
            <th>Вольер</th>
            <th>Дата заселения</th>
            <th>Дата выселения</th>
          </tr>
          </thead>

          <tbody>
          <tr v-for="item in placements" :key="item.id">
            <td>{{ getName(enclosures, item.enclosure) }}</td>
            <td>{{ item.start_date }}</td>
            <td>{{ item.end_date || 'Не указана' }}</td>
          </tr>
          </tbody>
        </v-table>

        <p v-if="!placements.length" class="text-grey mt-3">
          Сведения о размещении отсутствуют
        </p>
      </v-card>

      <v-row>
        <v-col cols="12" md="6">
          <v-card class="pa-5">
            <h2 class="mb-4">Смотрители</h2>

            <v-list>
              <v-list-item
                  v-for="employee in keepers"
                  :key="employee.id"
                  :title="employee.full_name"
                  :subtitle="employee.phone"
                  prepend-icon="mdi-account"
              />
            </v-list>

            <p v-if="!keepers.length">Смотрители не назначены</p>
          </v-card>
        </v-col>

        <v-col cols="12" md="6">
          <v-card class="pa-5">
            <h2 class="mb-4">Ветеринары</h2>

            <v-list>
              <v-list-item
                  v-for="employee in veterinarians"
                  :key="employee.id"
                  :title="employee.full_name"
                  :subtitle="employee.phone"
                  prepend-icon="mdi-medical-bag"
              />
            </v-list>

            <p v-if="!veterinarians.length">Ветеринары не назначены</p>
          </v-card>
        </v-col>
      </v-row>

    </template>

  </v-container>
</template>

<script>
import api from '../api'
import AnimalProfileEditor from '../components/AnimalProfileEditor.vue'
export default {
  components: {
    AnimalProfileEditor
  },

  data() {
    return {
      animal: null,
      species: null,
      habitat: null,
      department: null,
      bird: null,
      reptile: null,

      diets: [],
      animalDiets: [],
      enclosures: [],
      placements: [],
      keepers: [],
      veterinarians: [],

      loading: false,
      error: ''
    }
  },

  methods: {
    getName(items, id) {
      return items.find(item => item.id === id)?.name || '—'
    },

    async getList(url) {
      const response = await api.get(url)
      return response.data.results || response.data
    },

    async loadData() {
      this.loading = true
      this.error = ''

      const id = Number(this.$route.params.id)

      try {
        const response = await api.get(`/api/animals/${id}/`)
        this.animal = response.data

        const [
          species,
          habitat,
          department,
          birds,
          reptiles,
          diets,
          animalDiets,
          enclosures,
          placements,
          employees,
          keeperAssignments,
          vetAssignments
        ] = await Promise.all([
          api.get(`/api/species/${this.animal.species}/`),
          api.get(`/api/habitat-zones/${this.animal.habitat}/`),
          api.get(`/api/departments/${this.animal.department}/`),
          this.getList('/api/birds/'),
          this.getList('/api/reptiles/'),
          this.getList('/api/diets/'),
          this.getList('/api/animal-diets/'),
          this.getList('/api/enclosures/'),
          this.getList('/api/animal-enclosures/'),
          this.getList('/api/employees/'),
          this.getList('/api/animal-keepers/'),
          this.getList('/api/veterinarian-assignments/')
        ])

        this.species = species.data
        this.habitat = habitat.data
        this.department = department.data

        this.bird = birds.find(item => item.animal === id)
        this.reptile = reptiles.find(item => item.animal === id)

        this.diets = diets
        this.animalDiets = animalDiets.filter(item => item.animal === id)

        this.enclosures = enclosures
        this.placements = placements.filter(item => item.animal === id)

        const keeperIds = keeperAssignments
            .filter(item => item.animal === id)
            .map(item => item.employee)

        const vetIds = vetAssignments
            .filter(item => item.animal === id)
            .map(item => item.employee)

        this.keepers = employees.filter(
            item => keeperIds.includes(item.id)
        )

        this.veterinarians = employees.filter(
            item => vetIds.includes(item.id)
        )

      } catch (e) {
        this.error = 'Не удалось загрузить информацию о животном'
        console.error(e)
      } finally {
        this.loading = false
      }
    }
  },

  mounted() {
    this.loadData()
  }
}
</script>