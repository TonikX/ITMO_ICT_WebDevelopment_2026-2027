<template>
  <div>
    <h1 class="mb-4">Аналитика</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="mb-6">
      <v-card-title class="pa-5">
        Количество альпинистов, покоривших каждую вершину
      </v-card-title>

      <v-table class="analytics-table">
        <thead>
          <tr>
            <th>Гора</th>
            <th class="text-center">Количество альпинистов</th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="mountain in summitCounts"
            :key="mountain.id"
          >
            <td>{{ mountain.name }}</td>

            <td class="text-center">
              {{ mountain.climber_count }}
            </td>
          </tr>

          <tr v-if="!loading && !error && summitCounts.length === 0">
            <td colspan="2" class="text-center">
              Данные отсутствуют
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-card class="mb-6">
      <v-card-title class="pa-5">
        Непокорённые вершины
      </v-card-title>

      <v-table class="analytics-table">
        <thead>
          <tr>
            <th>Название</th>
            <th>Страна</th>
            <th>Регион</th>
            <th class="text-center">Высота, м</th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="mountain in unclimbed"
            :key="mountain.id"
          >
            <td>{{ mountain.name }}</td>
            <td>{{ mountain.country }}</td>
            <td>{{ mountain.region }}</td>

            <td class="text-center">
              {{ mountain.height_m }}
            </td>
          </tr>

          <tr v-if="!loading && !error && unclimbed.length === 0">
            <td colspan="4" class="text-center">
              Непокорённых вершин нет
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-card class="mb-6">
      <v-card-title class="pa-5">
        Количество успешных восхождений альпинистов
      </v-card-title>

      <v-table class="analytics-table">
        <thead>
          <tr>
            <th>ФИО альпиниста</th>

            <th
              v-for="mountain in mountainColumns"
              :key="mountain.mountain_id"
              class="text-center"
            >
              {{ mountain.mountain_name }}
            </th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="climber in ascentCounts"
            :key="climber.climber_id"
          >
            <td>{{ climber.climber_name }}</td>

            <td
              v-for="mountain in climber.mountains"
              :key="mountain.mountain_id"
              class="text-center"
            >
              {{ mountain.ascent_count }}
            </td>
          </tr>

          <tr v-if="!loading && !error && ascentCounts.length === 0">
            <td
              :colspan="mountainColumns.length + 1"
              class="text-center"
            >
              Данные отсутствуют
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>
  </div>
</template>

<script>
import api from '../api'

export default {
  name: 'Analytics',

  data() {
    return {
      summitCounts: [],
      unclimbed: [],
      ascentCounts: [],
      loading: true,
      error: ''
    }
  },

  computed: {
    mountainColumns() {
      if (this.ascentCounts.length === 0) {
        return []
      }

      return this.ascentCounts[0].mountains
    }
  },

  mounted() {
    this.loadAnalytics()
  },

  methods: {
    async loadAnalytics() {
      this.error = ''
      this.loading = true

      try {
        const [summits, mountains, climbers] =
          await Promise.all([
            api.get('api/mountains/summit-counts/'),
            api.get('api/mountains/unclimbed/'),
            api.get('api/climbers/ascent-counts/')
          ])

        this.summitCounts = summits.data
        this.unclimbed = mountains.data
        this.ascentCounts = climbers.data
      } catch (error) {
        this.error = 'Не удалось загрузить аналитические данные'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.analytics-table :deep(th) {
  font-size: 16px;
  font-weight: 600;
  padding: 18px 20px;
}

.analytics-table :deep(td) {
  font-size: 16px;
  padding: 18px 20px;
  vertical-align: middle;
}

.v-card-title {
  white-space: normal;
}
</style>