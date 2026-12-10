<script>
import WarriorForm from '../components/WarriorForm.vue'
import { api, session, errorMessage } from '../session.js'
export default {
  components: { WarriorForm },
  data() { return { session, rows: [], page: 1, more: false, count: 0, error: '', busy: false, loaded: false } },
  mounted() { if (session.user) this.fetchPage() },
  methods: {
    async fetchPage(page = 1) {
      this.error = ''
      this.busy = true
      try {
        const { data } = await api.get('practice/warriors/', { params: { page, ordering: '-id' } })
        this.rows = data.results
        this.page = page
        this.count = data.count
        this.more = Boolean(data.next)
        this.loaded = true
      } catch (error) { this.error = errorMessage(error) }
      finally { this.busy = false }
    },
  },
}
</script>
<template>
  <h1>Воины</h1>
  <p v-if="!session.user"><router-link to="/login">Войдите для просмотра списка</router-link>.</p>
  <template v-else>
    <v-btn :disabled="busy" @click="fetchPage()">Обновить список</v-btn>
    <p v-if="error" role="alert">{{ error }}</p>
    <table v-if="rows.length"><caption>Всего воинов: {{ count }}</caption><thead><tr><th>Имя</th><th>Раса</th><th>Уровень</th></tr></thead>
      <tbody><tr v-for="row in rows" :key="row.id"><td>{{ row.name }}</td><td>{{ row.race_display }}</td><td>{{ row.level }}</td></tr></tbody></table>
    <p v-else-if="loaded">Список пуст.</p>
    <nav v-if="more || page > 1" aria-label="Страницы"><button :disabled="busy || page === 1" @click="fetchPage(page-1)">Назад</button>
      <span>{{ page }}</span><button :disabled="busy || !more" @click="fetchPage(page+1)">Далее</button></nav>
    <warrior-form v-if="session.user.is_staff" @created="fetchPage()" />
  </template>
</template>
