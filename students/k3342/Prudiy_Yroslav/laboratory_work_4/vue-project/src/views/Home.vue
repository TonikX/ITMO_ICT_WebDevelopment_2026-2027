<script setup>
import { ref, onMounted } from 'vue'
import { api, message } from '../api'
import { menu } from '../router'
const stats = ref([]), error = ref('')
async function load() {
  error.value = ''
  try {
    const [books,copies,readers,loans] = await Promise.all(['books','copies','readers','loans'].map(k=>api.get('/api/'+k+'/')))
    stats.value = [
      ['books','Изданий',books.length],['copies','В фонде',copies.filter(c=>!c.written_off_at).length],
      ['readers','Читателей',readers.filter(r=>!r.excluded_at).length],['loans','На руках',loans.filter(l=>!l.closed_at).length]
    ]
  } catch (e) { error.value = message(e) }
}
onMounted(load)
</script>
<template>
  <section class="hero">
    <div class="eyebrow">{{ new Date().toLocaleDateString('ru-RU',{ weekday:'long', day:'numeric', month:'long' }) }}</div>
    <h1>Обзор библиотеки</h1>
    <v-btn color="#f0c992" prepend-icon="mdi-plus" to="/loans?new=1">Выдать книгу</v-btn>
    <v-btn class="ml-2" variant="text" to="/readers?new=1">Записать читателя</v-btn>
  </section>
  <v-alert v-if="error" type="error">{{ error }} <v-btn @click="load">Повторить</v-btn></v-alert>
  <v-progress-linear v-else-if="!stats.length" indeterminate/>
  <div class="stats">
    <v-card v-for="[key,title,count] in stats" :key="key" :to="{name:key}" class="panel">
      <v-icon class="float-right" color="primary" :icon="'mdi-'+menu.find(m=>m[0]===key)[2]"/>
      {{ title }}<strong>{{ count }}</strong>
    </v-card>
  </div>
  <h2>Разделы</h2>
  <div class="dual">
    <v-card v-for="[key,title,icon] in menu.slice(1,8)" :key="key" :to="{name:key}" class="shortcut">
      <v-icon color="primary" :icon="'mdi-'+icon"/>{{ title }}<v-spacer/><v-icon icon="mdi-chevron-right"/>
    </v-card>
  </div>
</template>
