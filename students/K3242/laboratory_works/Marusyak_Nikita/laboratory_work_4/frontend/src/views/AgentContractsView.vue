<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../services/api'

const route = useRoute()
const agent = ref(null)
const error = ref('')
const loading = ref(false)

const headers = [
  { title: 'Номер договора', key: 'number' },
  { title: 'Тип договора', key: 'type_label' },
  { title: 'Дата заключения', key: 'signed_at' },
  { title: 'Начало действия', key: 'start_date' },
  { title: 'Окончание действия', key: 'end_date' },
]

const rows = computed(() => (agent.value?.contracts ?? []).map(c => ({
  ...c,
  type_label: c.contract_type === 'individual'
    ? 'Индивидуальный' : 'Коллективный',
})))

onMounted(async () => {
  loading.value = true
  try {
    const response = await api.get(`/api/agents/${route.params.id}/contracts/`)
    agent.value = response.data
  } catch {
    error.value = 'Не удалось загрузить договоры агента'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <v-container class="py-8">
    <v-btn to="/agents" variant="text" prepend-icon="mdi-arrow-left">
      Все страховые агенты
    </v-btn>

    <h1 class="my-6">Договоры агента {{ agent?.full_name }}</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card>
      <v-data-table
        :headers="headers"
        :items="rows"
        :loading="loading"
        no-data-text="У агента нет договоров"
      />
    </v-card>
  </v-container>
</template>
