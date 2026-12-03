<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { dateText, errorText, fullName, http } from '../api'
import { organizationFields, personFields } from '../fields'
import EditDialog from '../components/EditDialog.vue'

const props = defineProps({ kind: String })
const route = useRoute()
const organization = computed(() => props.kind === 'organizations')
const fields = computed(() => organization.value ? organizationFields : personFields)
const client = ref(null)
const related = ref([])
const error = ref('')
const analyticsError = ref('')
const loading = ref(true)
const analyticsLoading = ref(false)
const checked = ref(false)
const dialog = ref(false)

async function load() {
  loading.value = true
  error.value = ''
  try {
    const suffix = organization.value ? 'nested/' : ''
    const { data } = await http.get(`/api/${props.kind}/${route.params.id}/${suffix}`)
    client.value = data
  } catch (err) {
    error.value = errorText(err)
  } finally {
    loading.value = false
  }
}

async function showRelated() {
  analyticsLoading.value = true
  analyticsError.value = ''
  checked.value = false
  related.value = []
  try {
    const suffix = organization.value ? 'same-agents' : 'colleagues'
    const { data } = await http.get(`/api/analytics/${props.kind}/${route.params.id}/${suffix}/`)
    related.value = data
    checked.value = true
  } catch (err) {
    analyticsError.value = errorText(err)
  } finally {
    analyticsLoading.value = false
  }
}

onMounted(load)
</script>

<template>
  <v-btn to="/clients" variant="text" prepend-icon="mdi-arrow-left" class="mb-4">
    К клиентам
  </v-btn>
  <v-alert v-if="error" type="error" class="mb-4">
    {{ error }}
    <v-btn variant="text" @click="load">
      Повторить
    </v-btn>
  </v-alert>
  <v-progress-linear v-if="loading" indeterminate color="primary" />
  <template v-if="client">
    <div class="page-heading">
      <h1>
        {{ organization ? client.full_name : fullName(client) }}
      </h1>
      <v-btn color="primary" @click="dialog = true">
        Изменить данные
      </v-btn>
    </div>
    <v-card class="pa-6 mb-6">
      <v-row>
        <v-col v-for="field in fields" :key="field.key" cols="12" md="4">
          <div class="data-label">
            {{ field.label }}
          </div>
          <div class="data-value">
            {{ field.type === 'date' ? dateText(client[field.key]) : client[field.key] || '-' }}
          </div>
        </v-col>
      </v-row>
    </v-card>
    <template v-if="organization">
      <h2 class="section-title">
        Договоры организации
      </h2>
      <v-card class="mb-6">
        <v-data-table
          :items="client.contracts"
          :headers="[{ title: 'Номер', key: 'id' }, { title: 'Дата заключения', key: 'conclusion_date' }, { title: 'Начало', key: 'start_date' }, { title: 'Окончание', key: 'end_date' }]"
        >
          <template #item.id="{ item }">
            <router-link :to="`/contracts/${item.id}`">
              № {{ item.id }}
            </router-link>
          </template>
          <template #item.conclusion_date="{ item }">
            {{ dateText(item.conclusion_date) }}
          </template>
          <template #item.start_date="{ item }">
            {{ dateText(item.start_date) }}
          </template>
          <template #item.end_date="{ item }">
            {{ dateText(item.end_date) }}
          </template>
        </v-data-table>
      </v-card>
    </template>
    <h2 class="section-title">
      {{ organization ? 'Организации с теми же агентами' : 'Застрахованные по общим договорам' }}
    </h2>
    <v-btn variant="outlined" class="mb-4" :loading="analyticsLoading" @click="showRelated">
      Показать по действующим договорам
    </v-btn>
    <v-alert v-if="analyticsError" type="error" class="mb-4">
      {{ analyticsError }}
    </v-alert>
    <template v-if="checked">
      <v-card v-if="organization">
        <v-data-table
          :items="related"
          :headers="[{ title: 'Код', key: 'code' }, { title: 'Организация', key: 'full_name' }]"
        >
          <template #item.full_name="{ item }">
            <router-link :to="`/organizations/${item.id}`">
              {{ item.full_name }}
            </router-link>
          </template>
        </v-data-table>
      </v-card>
      <template v-else>
        <v-alert v-if="!related.length" type="info" variant="tonal">
          Действующих коллективных договоров не найдено
        </v-alert>
        <v-card v-for="contract in related" :key="contract.contract_id" class="pa-5 mb-4">
          <h3 class="mb-2">
            <router-link :to="`/contracts/${contract.contract_id}`">
              Договор № {{ contract.contract_id }}
            </router-link>
          </h3>
          <p class="mb-4">
            {{ contract.organization }}. Действует до {{ dateText(contract.end_date) }}
          </p>
          <v-data-table
            :items="contract.insured_persons"
            :headers="[{ title: 'ФИО', key: 'individual' }, { title: 'Возраст', key: 'age' }, { title: 'Категория риска', key: 'risk_category' }]"
          />
        </v-card>
      </template>
    </template>
    <EditDialog
      v-model="dialog"
      :resource="kind"
      title="Данные клиента"
      :fields="fields"
      :record="client"
      @saved="load"
    />
  </template>
</template>
