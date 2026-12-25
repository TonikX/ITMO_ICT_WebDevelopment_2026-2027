<script>
export default {
  props:{warriors:{type:Array,required:true}},
  data:()=>({labels:{s:'Студент',d:'Разработчик',t:'Тимлид'}})
}
</script>
<template>
  <p v-if="!warriors.length">Список пуст</p>
  <v-list v-else>
    <v-list-item v-for="w in warriors" :key="w.id" :title="w.name" :subtitle="labels[w.race]" prepend-icon="mdi-shield-outline"/>
  </v-list>
</template>
