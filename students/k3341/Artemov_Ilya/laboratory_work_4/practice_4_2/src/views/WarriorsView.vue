<script setup>
import axios from 'axios'
import { onMounted, ref } from 'vue'
import WarriorForm from '../components/WarriorForm.vue'
import WarriorList from '../components/WarriorList.vue'

const api = axios.create({ baseURL: import.meta.env.VITE_PRACTICE_API_URL || 'http://127.0.0.1:8005' })
const path = '/war/warriors/'
const warriors = ref(null)
const busy = ref(false)
const createdId = ref(0)
const errorMessage = ref('')

async function fetchWarriors() {
  busy.value = true
  errorMessage.value = ''
  try {
    warriors.value = (await api.get(path)).data
  } catch {
    errorMessage.value = 'Не удалось получить список воинов. Проверьте запуск API практики.'
  } finally {
    busy.value = false
  }
}
onMounted(fetchWarriors)

async function createWarrior(payload) {
  busy.value = true
  errorMessage.value = ''
  try {
    const { data } = await api.post(path, payload)
    warriors.value.push(data)
    createdId.value = data.id
  } catch (error) {
    const fields = error.response?.data
    errorMessage.value = fields ? Object.values(fields).flat().join(' ') : 'Не удалось добавить воина.'
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <h1>Портал воинов</h1>
  <button type="button" :disabled="busy" @click="fetchWarriors">Получить список воинов</button>
  <p v-if="errorMessage" role="alert">{{ errorMessage }}</p>
  <template v-if="warriors">
    <warrior-form :busy="busy" :created-id="createdId" @create="createWarrior" />
    <h2>Список воинов</h2>
    <warrior-list :warriors="warriors" />
  </template>
</template>
