<script setup>
import { onMounted, ref } from 'vue'
import { api, errorText } from '../api'
import WarriorList from '../components/WarriorList.vue'
import WarriorForm from '../components/WarriorForm.vue'

const warriors = ref([])
const error = ref('')
const loading = ref(false)

async function load() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get('/war/warriors/list/')
    warriors.value = data
  } catch (err) {
    error.value = errorText(err)
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <h1>
    Воины
  </h1>
  <WarriorForm @saved="load" />
  <button :disabled="loading" @click="load">
    Обновить список
  </button>
  <p v-if="error" class="error">
    {{ error }}
  </p>
  <p v-if="loading">
    Загрузка...
  </p>
  <WarriorList v-else :warriors="warriors" />
</template>
