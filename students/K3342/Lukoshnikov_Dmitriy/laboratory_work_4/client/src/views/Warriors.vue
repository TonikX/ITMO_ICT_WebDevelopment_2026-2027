<script>
import WarriorForm from '../components/WarriorForm.vue'
import WarriorList from '../components/WarriorList.vue'
import { api, errorText } from '../api'
export default {
  components: {WarriorList,WarriorForm},
  data() { return { warriors:[], error:'' } },
  methods: {
    async fetchWarriors() {
      this.error = ''
      try {
        const response = await api.get('warriors/list/')
        this.warriors = response.data.results
      } catch(e) { this.error = errorText(e) }
    }
  },
  mounted() { this.fetchWarriors() }
}
</script>
<template>
  <div class="practice">
    <router-link to="/hi">← Практика 4.2</router-link>
    <h1>Портал воинов</h1>
    <div class="two">
      <WarriorForm @created="fetchWarriors"/>
      <div class="panel stack">
        <v-btn class="secondary" @click="fetchWarriors">Получить список воинов</v-btn>
        <p v-if="error" class="error">{{ error }}</p>
        <WarriorList :warriors="warriors"/>
      </div>
    </div>
  </div>
</template>
