<script setup>
import { ref } from 'vue'
import { api } from '../api'
const warriors = ref([]),
  name = ref(''),
  race = ref('s'),
  error = ref('')
async function load(create = false) {
  error.value = ''
  try {
    if (create) {
      await api('/warrior/create1', 'POST', { name: name.value, race: race.value })
      name.value = ''
    }
    warriors.value = (await api('/warriors/list/')).results
  } catch (e) {
    error.value = e.message
  }
}
if (location.pathname === '/warriors') load()
</script>
<template>
  <section v-if="$route.path === '/hi'" class="panel">
    <h2>Привет, Vue!</h2>
    <RouterLink to="/warriors">Перейти к воинам</RouterLink>
  </section>
  <div v-else class="split">
    <section class="panel">
      <h2>Воины</h2>
      <v-btn @click="load()">Получить список воинов</v-btn>
      <p v-for="w in warriors" :key="w.id">{{ w.name }} · {{ w.race }}</p>
    </section>
    <form class="panel stack" @submit.prevent="load(true)">
      <h2>Создание воина</h2>
      <label>Имя<input required maxlength="120" v-model.trim="name" /></label>
      <label
        >Раса<select v-model="race">
          <option value="s">Student</option>
          <option value="d">Developer</option>
          <option value="t">Teamlead</option>
        </select></label
      >
      <v-btn type="submit">Создать</v-btn>
      <p v-if="error" role="alert">{{ error }}</p>
    </form>
  </div>
</template>
