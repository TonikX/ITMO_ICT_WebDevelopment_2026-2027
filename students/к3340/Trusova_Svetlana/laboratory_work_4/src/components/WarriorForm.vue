<script>
import axios from 'axios'
export default {
  emits:['created'],
  data:()=>({name:'',race:'s',error:'',loading:false}),
  methods:{
    async create(){
      if(!this.name.trim()){this.error='Введите имя';return}
      this.loading=true
      this.error=''
      try{
        await axios.post('http://127.0.0.1:8001/warrior/create1',{name:this.name.trim(),race:this.race})
        this.name=''
        this.$emit('created')
      }catch(e){
        this.error=e.response?.data?Object.values(e.response.data).flat().join(' '):'Нет связи с сервером практики'
      }finally{this.loading=false}
    }
  }
}
</script>
<template>
  <form class="panel" @submit.prevent="create">
    <h2>Новый воин</h2>
    <v-text-field label="Имя" v-model="name" maxlength="120" required/>
    <v-select label="Раса" v-model="race" :items="[{title:'Студент',value:'s'},{title:'Разработчик',value:'d'},{title:'Тимлид',value:'t'}]"/>
    <p v-if="error" role="alert">{{error}}</p>
    <v-btn type="submit" color="primary" :loading="loading">Создать</v-btn>
  </form>
</template>
