<script setup>
import axios from 'axios'
import { ref } from 'vue'
const emit = defineEmits(['created'])
const name = ref(''),
  race = ref('s'),
  error = ref('')
async function add() {
  error.value = ''
  try {
    await axios.post('http://127.0.0.1:8001/warrior/create1', {
      name: name.value,
      race: race.value,
    })
    name.value = ''
    emit('created')
  } catch {
    error.value = 'Проверьте имя и подключение к серверу'
  }
}
</script>
<template>
  <form @submit.prevent="add">
    <input
      placeholder="Имя"
      required
      maxlength="120"
      v-model.trim="name"
    /><select v-model="race">
      <option value="s">Студент</option>
      <option value="d">Разработчик</option>
      <option value="t">Тимлид</option></select
    ><v-btn type="submit" color="#14594f">Добавить</v-btn>
    <p>{{ error }}</p>
  </form>
</template>
