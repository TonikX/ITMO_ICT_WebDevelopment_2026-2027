<script setup>
import { ref, computed, watch } from 'vue'
import { authToken } from '../services/auth'
import api from '../services/api'

const organizations = ref([])
const persons = ref([])
const contracts = ref([])
const cases = ref([])
const loading = ref(false)
const error = ref('')

const metrics = computed(() => [
  {
    title: 'Организации',
    value: organizations.value.length,
    icon: 'mdi-domain',
    to: '/organizations',
  },
  {
    title: 'Физические лица',
    value: persons.value.length,
    icon: 'mdi-account-group-outline',
    to: '/persons',
  },
  {
    title: 'Индивидуальные договоры',
    value: contracts.value.filter(c => c.contract_type === 'individual').length,
    icon: 'mdi-file-document-outline',
    to: '/individual-contracts',
  },
  {
    title: 'Коллективные договоры',
    value: contracts.value.filter(c => c.contract_type === 'collective').length,
    icon: 'mdi-file-document-multiple-outline',
    to: '/collective-contracts',
  },
  {
    title: 'Страховые случаи',
    value: cases.value.length,
    icon: 'mdi-clipboard-alert-outline',
    to: '/cases',
  },
  {
    title: 'Случаи на рассмотрении',
    value: cases.value.filter(c => c.decision === 'pending').length,
    icon: 'mdi-clock-outline',
    to: '/cases',
  },
])

async function load() {
  if (!authToken.value) return

  loading.value = true
  error.value = ''

  try {
    const [orgs, people, policies, events] = await Promise.all([
      api.get('/api/organizations/'),
      api.get('/api/persons/'),
      api.get('/api/contracts/'),
      api.get('/api/cases/'),
    ])

    organizations.value = orgs.data.results ?? orgs.data
    persons.value = people.data.results ?? people.data
    contracts.value = policies.data.results ?? policies.data
    cases.value = events.data.results ?? events.data
  } catch {
    error.value = 'Не удалось загрузить показатели страховой системы'
  } finally {
    loading.value = false
  }
}

watch(authToken, load, { immediate: true })
</script>

<template>
  <v-container class="py-8">
    <template v-if="!authToken">
      <v-card class="pa-8" elevation="1">
        <v-icon color="indigo-darken-4" size="64">
          mdi-shield-check
        </v-icon>

        <h1 class="my-4">Страховая компания</h1>

        <p class="mb-6">
          Информационная система управления страховыми
          договорами, клиентами и страховыми случаями.
        </p>

        <v-btn to="/login" color="indigo-darken-4" class="mr-3">
          Войти в систему
        </v-btn>

        <v-btn to="/register" variant="outlined">
          Регистрация
        </v-btn>
      </v-card>
    </template>

    <template v-else>
      <div class="d-flex align-center justify-space-between mb-6">
        <h1>Обзор страховой компании</h1>

        <v-btn
          variant="outlined"
          prepend-icon="mdi-refresh"
          :loading="loading"
          @click="load"
        >
          Обновить
        </v-btn>
      </div>

      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>

      <v-row>
        <v-col
          v-for="metric in metrics"
          :key="metric.title"
          cols="12"
          sm="6"
          lg="4"
        >
          <v-card
            :to="metric.to"
            class="pa-6"
            elevation="1"
            rounded="lg"
          >
            <v-icon size="32" color="indigo-darken-4">
              {{ metric.icon }}
            </v-icon>

            <div class="text-body-1 mt-4">{{ metric.title }}</div>

            <div class="text-h3 font-weight-bold mt-2">
              {{ loading || error ? '—' : metric.value }}
            </div>

            <div class="text-primary mt-4">
              Открыть раздел
              <v-icon size="small">mdi-arrow-right</v-icon>
            </div>
          </v-card>
        </v-col>
      </v-row>
    </template>
  </v-container>
</template>
