<script>
export default {
  props: { warriors: {type:Array,required:true} },
  data() { return { races:{s:'student',d:'developer',t:'teamlead'} } }
}
</script>
<template>
  <div>
    <div v-for="w in warriors" :key="w.id" class="row offer"><b>{{ w.name }}</b><span class="push">{{ races[w.race] || w.race }}</span></div>
    <p v-if="!warriors.length">Список пуст</p>
  </div>
</template>
