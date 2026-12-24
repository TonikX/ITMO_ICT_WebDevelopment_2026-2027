<script setup>
import { ref, onMounted } from 'vue'

const data = ref(null)

onMounted(async () => {
  const response = await fetch('http://127.0.0.1:8000/api/rooms')
  data.value = await response.json()
})
</script>

<template>
  <v-app>
    <v-main>
      <router-view />
      <h1>Данные с Django</h1>
      <pre>{{ data }}</pre>
    </v-main>
  </v-app>
</template>