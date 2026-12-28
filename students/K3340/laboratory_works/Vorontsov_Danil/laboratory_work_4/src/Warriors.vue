<script>
import { api, run } from './api'
import WarriorForm from './WarriorForm.vue'
import WarriorList from './WarriorList.vue'

export default {
  components: { WarriorForm, WarriorList },
  data: () => ({ warriors: [] }),
  mounted() { this.load() },
  methods: {
    load() {
      run(async () => { this.warriors = await api('practice-3-2/warriors/') })
    }
  }
}
</script>
<template>
  <h1>Практика 4.2. Воины</h1>
  <WarriorForm @created="load" />
  <v-btn @click="load">Получить список воинов</v-btn>
  <WarriorList :warriors="warriors" />
  <router-link to="/">Вернуться в клуб</router-link>
</template>
