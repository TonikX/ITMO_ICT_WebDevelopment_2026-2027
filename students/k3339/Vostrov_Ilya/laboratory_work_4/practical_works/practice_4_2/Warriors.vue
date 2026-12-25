<script setup>
import { onMounted, ref } from 'vue'
import axios from 'axios'
import WarriorList from './WarriorList.vue'
import WarriorForm from './WarriorForm.vue'
const warriors = ref([]),
  error = ref('')
async function load() {
  error.value = ''
  try {
    warriors.value = (
      await axios.get('http://127.0.0.1:8001/warriors/list/')
    ).data.results
  } catch {
    error.value = 'Сервер практики недоступен'
  }
}
onMounted(load)
</script>
<template>
  <h1>Воины</h1>
  <p>{{ error }}</p>
  <WarriorList :warriors="warriors" /><WarriorForm @created="load" />
</template>
