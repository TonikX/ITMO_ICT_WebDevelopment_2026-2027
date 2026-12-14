<script>
import { api, apiError, tokenConfig } from '../api.js'

const indicators = [
  { title: 'Книги', endpoint: '/api/books/', icon: 'mdi-book-open-variant-outline' },
  { title: 'Экземпляры', endpoint: '/api/copies/', icon: 'mdi-bookshelf' },
  { title: 'Читатели', endpoint: '/api/readers/', icon: 'mdi-account-group-outline' },
  { title: 'Читальные залы', endpoint: '/api/rooms/', icon: 'mdi-door-open' },
]

export default {
  data() {
    return { indicators, counts: null, loading: false, error: '', forbidden: false }
  },
  mounted() {
    this.loadStatistics()
  },
  methods: {
    async loadStatistics() {
      if (this.loading) return
      this.loading = true
      this.error = ''
      this.forbidden = false
      try {
        const responses = await Promise.all(indicators.map(({ endpoint }) => api.get(endpoint, tokenConfig())))
        this.counts = responses.map(({ data }) => data.length)
      } catch (error) {
        this.counts = null
        this.forbidden = error.response?.status === 403
        this.error = this.forbidden ? 'Статистика библиотеки доступна только сотрудникам.' : apiError(error)
      } finally {
        this.loading = false
      }
    },
  },
}
</script>

<template>
  <section aria-labelledby="dashboard-title">
    <div class="dashboard-heading">
      <h1 id="dashboard-title" class="page-title">Сводка библиотеки</h1>
      <v-btn
        v-if="!forbidden"
        class="action" color="primary" variant="tonal" prepend-icon="mdi-refresh"
        :loading="loading" @click="loadStatistics"
      >
        Обновить
      </v-btn>
    </div>

    <v-progress-linear
      v-if="loading" class="mb-4" color="primary" indeterminate aria-label="Загрузка статистики"
    />
    <v-alert v-if="error" role="alert" :type="forbidden ? 'info' : 'error'" variant="tonal" :icon="false">
      {{ error }}
    </v-alert>

    <v-row v-if="!error">
      <v-col v-for="(item, index) in indicators" :key="item.endpoint" cols="12" sm="6" lg="3">
        <v-card class="panel statistic pa-5" rounded="lg">
          <span class="statistic-icon"><v-icon :icon="item.icon" size="22" aria-hidden="true" /></span>
          <h2 class="statistic-label">{{ item.title }}</h2>
          <p class="statistic-value">{{ counts ? counts[index] : '—' }}</p>
        </v-card>
      </v-col>
    </v-row>
  </section>
</template>

<style scoped>
.dashboard-heading { display: flex; align-items: end; justify-content: space-between; gap: 16px; margin-bottom: 26px; }
.statistic { height: 100%; }
.statistic-icon {
  display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 9px;
  background: #eaf1ed; color: #285849;
}
.statistic-label { color: var(--muted); font-size: .97rem; font-weight: 570; margin: 15px 0 5px; }
.statistic-value { font-size: 2rem; line-height: 1.1; font-weight: 730; }
@media (max-width: 480px) { .dashboard-heading { align-items: start; flex-direction: column; } }
</style>
