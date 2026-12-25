<script setup>
import { ref, onMounted } from 'vue'
import { api, errorText } from '../api'
import { auth } from '../auth'
import { statusLabel } from '../library'
const genres = ref([]), platforms = ref([]), popularity = ref([]), mine = ref([])
const loading = ref(true), error = ref('')
function width(row, rows) { return 100 * row.game_count / Math.max(1,...rows.map(x=>x.game_count)) + '%' }
onMounted(async () => {
  try {
    const results = await Promise.all(['genres','platforms','popularity',...(auth.user?['my']:[])].map(async name => (await api.get(`/api/stats/${name}/`)).data))
    ;[genres.value,platforms.value,popularity.value] = results
    if (auth.user) mine.value=results[3]
  } catch(e) { error.value=errorText(e) } finally { loading.value=false }
})
</script>
<template>
  <div class="page-heading"><div><h1>Статистика</h1><p class="subtitle">Распределение каталога по жанрам и платформам, оценки и игровой прогресс.</p></div></div>
  <v-progress-linear v-if="loading" indeterminate color="primary" />
  <v-alert v-else-if="error" type="error">{{error}}</v-alert>
  <div v-else class="stack">
    <div class="grid">
      <section v-for="group in [{title:'Игры по жанрам',rows:genres},{title:'Игры по платформам',rows:platforms}]" :key="group.title" class="panel">
        <h2 class="section-title">{{group.title}}</h2>
        <p v-if="!group.rows.length">Нет данных.</p>
        <div v-for="item in group.rows" :key="item.id">
          <div class="stat-row"><span>{{item.name}}</span><strong>{{item.game_count}}</strong></div>
          <div class="bar" aria-hidden="true"><span :style="{width:width(item,group.rows)}"></span></div>
        </div>
      </section>
    </div>
    <section class="panel"><h2 class="section-title">Популярность игр</h2>
      <v-table v-if="popularity.length"><thead><tr><th>Игра</th><th>Пользователи</th><th>Средняя оценка</th></tr></thead>
        <tbody><tr v-for="item in popularity" :key="item.id"><td><RouterLink :to="{name:'game',params:{id:item.id}}">{{item.title}}</RouterLink></td>
          <td>{{item.user_count}}</td><td>{{item.average_rating==null?'—':Number(item.average_rating).toFixed(1)}}</td></tr></tbody></v-table>
      <p v-else>Нет данных.</p>
    </section>
    <section class="panel"><h2 class="section-title">Мой прогресс</h2>
      <p v-if="!auth.user"><RouterLink to="/login">Войдите</RouterLink>, чтобы увидеть личную статистику.</p>
      <v-table v-else-if="mine.length"><thead><tr><th>Статус</th><th>Количество игр</th><th>Время (мин.)</th></tr></thead>
        <tbody><tr v-for="item in mine" :key="item.status"><td>{{statusLabel(item.status)}}</td><td>{{item.game_count}}</td><td>{{item.total_minutes}}</td></tr></tbody></v-table>
      <p v-else>Добавьте игры в личную библиотеку.</p>
    </section>
  </div>
</template>
