<script>
import { api, errorText } from '../api'
export default {
  emits:['created'],
  data() { return { name:'', race:'', error:'', saving:false } },
  methods: {
    async createWarrior() {
      this.saving = true
      this.error = ''
      try {
        await api.post('warrior/create1',{name:this.name,race:this.race})
        this.name = ''
        this.race = ''
        this.$emit('created')
      } catch(e) { this.error = errorText(e) }
      finally { this.saving = false }
    }
  }
}
</script>
<template>
  <form class="panel stack" @submit.prevent="createWarrior">
    <h2>Создание воина</h2>
    <label>Имя<input v-model.trim="name" required maxlength="120"></label>
    <label>Раса<select v-model="race" required><option disabled value="">Выберите расу</option><option value="s">student</option><option value="d">developer</option><option value="t">teamlead</option></select></label>
    <v-btn class="primary" type="submit" :loading="saving">Создать</v-btn>
    <p v-if="error" class="error">{{ error }}</p>
  </form>
</template>
