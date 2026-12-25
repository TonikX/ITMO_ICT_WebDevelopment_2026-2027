<script>
import axios from 'axios'
import WarriorList from '@/components/WarriorList.vue'
import WarriorForm from '@/components/WarriorForm.vue'

export default {
  components:{WarriorList,WarriorForm},
  data:()=>({warriors:[],error:'',loading:false,count:0,offset:0}),
  mounted(){this.fetchWarriors()},
  methods:{
    async fetchWarriors(offset=0){
      this.loading=true
      this.error=''
      try{
        const {data}=await axios.get('http://127.0.0.1:8001/warriors/list/',{params:{offset}})
        this.warriors=data.results
        this.count=data.count
        this.offset=offset
      }catch{
        this.error='Не удалось загрузить список. Запустите practice.cmd и проверьте настройки CORS.'
      }finally{this.loading=false}
    }
  }
}
</script>
<template>
  <router-link to="/hi">К началу практики</router-link>
  <h1>Каталог воинов</h1>
  <div class="columns">
    <WarriorForm @created="fetchWarriors()"/>
    <section class="panel">
      <div class="bar"><h2>Воины · {{count}}</h2>
        <v-btn variant="tonal" :loading="loading" @click="fetchWarriors()">Получить список воинов</v-btn>
      </div>
      <p v-if="error" role="alert">{{error}}</p>
      <WarriorList v-else-if="!loading" :warriors="warriors"/>
      <div v-if="count>20" class="bar mt-4">
        <v-btn :disabled="loading||offset===0" @click="fetchWarriors(offset-20)">Назад</v-btn>
        <v-btn :disabled="loading||offset+20>=count" @click="fetchWarriors(offset+20)">Далее</v-btn>
      </div>
    </section>
  </div>
</template>
