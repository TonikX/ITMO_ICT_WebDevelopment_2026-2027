<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h2>Восхождения</h2>
      <v-spacer />
      <v-btn v-if="auth.isAdmin" color="#4F10AD" to="/ascents/new" prepend-icon="mdi-plus">Создать</v-btn>
    </div>
    <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>
    <v-row>
      <v-col v-for="a in ascents" :key="a.id" cols="12" md="6" lg="4">
        <v-card :color="cardColor(a.status)" class="pa-4" :to="`/ascents/${a.id}`">
          <h3>{{ a.mountain?.name || '—' }}</h3>
          <v-chip label> {{ a.status?.name || '—' }}</v-chip>
          <div class="mt-2 text-caption">
            Участников: {{ (a.participants || []).length }}
          </div>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { http } from '@/api/http'
import { RESOURCES } from '@/config'
import { auth } from '@/stores/auth'

const ascents = ref([])
const error = ref('')

function cardColor(status) {
  const name = status?.name?.toLowerCase() || ''
  if (name.includes('заверш')) return '#966BD6'
  if (name.includes('план')) return '#4D2982'
  if (name.includes('процесс')) return '#7F44D6'
  return '#300571'
}

onMounted(async () => {
  try {
    const { data } = await http.get(RESOURCES.ascents)
    ascents.value = data.results || data
  } catch (e) {
    error.value = `Не удалось загрузить восхождения: ${e.message}`
  }
})
</script>