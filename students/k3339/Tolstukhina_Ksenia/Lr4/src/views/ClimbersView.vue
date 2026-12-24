<template>
  <v-container>
    <h2 class="mb-4">Альпинисты</h2>
    <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>
    <v-table class="climbers-table">
      <thead>
        <tr><th>ФИО</th><th>Клуб</th><th>Страна</th><th>Email</th></tr>
      </thead>
      <tbody>
        <tr v-for="c in climbers" :key="c.id">
          <td>{{ c.fio || c.full_name || c.username }}</td>
          <td>{{ c.club_name || '–' }}</td>
          <td>{{ c.country }}</td>
          <td>{{ c.email }}</td>
        </tr>
      </tbody>
    </v-table>
  </v-container>
</template>

<style scoped>
.climbers-table {
  background-color: #e0cff9;
}
.climbers-table :deep(th) {
  background-color: #300571;   
  color: #ffffff;                
}
.climbers-table :deep(td) {
  color: #160c2c;  
}
</style>

<script setup>
import { ref, onMounted } from 'vue'
import { http } from '@/api/http'
import { RESOURCES } from '@/config'

const climbers = ref([])
const error = ref('')

onMounted(async () => {
  try {
    const { data } = await http.get(RESOURCES.climbers)
    climbers.value = data.results || data
  } catch (e) {
    error.value = 'Не удалось загрузить список альпинистов'
  }
})
</script>