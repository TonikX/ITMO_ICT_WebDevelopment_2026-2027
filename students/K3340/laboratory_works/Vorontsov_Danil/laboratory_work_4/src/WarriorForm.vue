<script>
import { api, run } from './api'
export default {
  emits: ['created'],
  data: () => ({ jobs: [], title:'', warrior:{ name:'', race:'human', level:1 } }),
  mounted() {
    run(async () => { this.jobs = await api('practice-3-2/professions/') })
  },
  methods: {
    addJob() {
      run(async () => {
        const job = await api('practice-3-2/professions/', 'POST', { title:this.title })
        this.jobs.push(job)
        this.warrior.profession = job.id
        this.title = ''
      })
    },
    create() {
      run(async () => {
        await api('practice-3-2/warriors/', 'POST', this.warrior)
        this.warrior.name = ''
        this.$emit('created')
      })
    }
  }
}
</script>
<template>
  <form class="row" @submit.prevent="addJob">
    <input required placeholder="Новая профессия" v-model.trim="title">
    <v-btn type="submit">Добавить профессию</v-btn>
  </form>
  <form class="row" @submit.prevent="create">
    <label>Имя<input required v-model.trim="warrior.name"></label>
    <label>Раса<select v-model="warrior.race"><option v-for="r in ['human','elf','dwarf','orc']" :key="r">{{ r }}</option></select></label>
    <label>Уровень<input type="number" min="0" required v-model="warrior.level"></label>
    <label>Профессия<select required v-model="warrior.profession"><option v-for="j in jobs" :key="j.id" :value="j.id">{{ j.title }}</option></select></label>
    <v-btn type="submit">Добавить воина</v-btn>
  </form>
</template>
