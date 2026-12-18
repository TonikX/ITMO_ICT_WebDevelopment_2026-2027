<template>
  <v-container>
    <h1 class="mb-5">Главная страница</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-progress-linear
      v-if="loading"
      indeterminate
      color="primary"
    />

    <template v-else-if="report">
      <v-row>
        <v-col cols="12" md="4">
          <v-card class="pa-5">
            <div>Всего номеров</div>
            <h1>{{ report.total_rooms }}</h1>
          </v-card>
        </v-col>

        <v-col cols="12" md="4">
          <v-card class="pa-5">
            <div>Свободные номера</div>
            <h1 class="text-success">
              {{ report.free_count }}
            </h1>
          </v-card>
        </v-col>

        <v-col cols="12" md="4">
          <v-card class="pa-5">
            <div>Номера с проживающими</div>
            <h1>{{ report.occupied_count }}</h1>
          </v-card>
        </v-col>
      </v-row>
    </template>

    <div class="mt-5">
      <v-btn to="/rooms" color="primary" class="mr-3">
        Номера
      </v-btn>

      <v-btn to="/stays" color="primary" class="mr-3">
        Заселение и выселение
      </v-btn>

      <v-btn to="/profile" variant="outlined">
        Личный кабинет
      </v-btn>
    </div>
  </v-container>
</template>

<script>
import api from '../services/api'

export default {
  data() {
    return {
      report: null,
      loading: false,
      error: '',
    }
  },

  async mounted() {
    this.loading = true

    try {
      const response = await api.get('/api/reports/free-rooms/')
      this.report = response.data
    } catch {
      this.error = 'Не удалось загрузить данные гостиницы'
    } finally {
      this.loading = false
    }
  },
}
</script>