<template>
  <v-container class="py-6" style="max-width: 1000px">
    <PageHeader
      title="Перерегистрация читателей"
      subtitle="Читатели, записавшиеся более года назад и не прошедшие перерегистрацию за последний год"
    >
      <v-btn
        color="error"
        prepend-icon="mdi-account-remove"
        :disabled="!preview.length"
        @click="confirmDialog = true"
      >
        Исключить ({{ preview.length }})
      </v-btn>
    </PageHeader>

    <!-- GET /api/readers/exclude-expired/ — предварительный просмотр -->
    <v-card>
      <v-progress-linear v-if="loading" indeterminate />
      <v-table>
        <thead><tr><th>Билет</th><th>ФИО</th><th>Телефон</th></tr></thead>
        <tbody>
          <tr v-for="r in preview" :key="r.id">
            <td>{{ r.ticket_number }}</td>
            <td><router-link :to="`/readers/${r.id}`">{{ r.full_name }}</router-link></td>
            <td>{{ r.phone }}</td>
          </tr>
          <tr v-if="!loading && !preview.length">
            <td colspan="3" class="text-medium-emphasis">Все читатели прошли перерегистрацию</td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-alert v-if="excluded.length" type="success" variant="tonal" class="mt-6" title="Исключены">
      {{ excluded.map((r) => r.full_name).join(', ') }}
    </v-alert>

    <!-- POST /api/readers/exclude-expired/ -->
    <ConfirmDialog
      v-model="confirmDialog"
      :text="`Исключить ${preview.length} читател(ей)? Им будет присвоен статус «Исключён».`"
      confirm-text="Исключить"
      :loading="running"
      @confirm="run"
    />
  </v-container>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import http from '@/api/http'
import { useNotifyStore } from '@/stores/notify'

const notify = useNotifyStore()
const preview = ref([])
const excluded = ref([])
const loading = ref(true)
const running = ref(false)
const confirmDialog = ref(false)

async function load() {
  loading.value = true
  try {
    preview.value = (await http.get('/api/readers/exclude-expired/')).data.readers
  } catch (e) {
    notify.error(e)
  } finally {
    loading.value = false
  }
}

async function run() {
  running.value = true
  try {
    const { data } = await http.post('/api/readers/exclude-expired/')
    excluded.value = data.readers
    notify.success(`Исключено читателей: ${data.excluded}`)
    confirmDialog.value = false
    load()
  } catch (e) {
    notify.error(e)
  } finally {
    running.value = false
  }
}

onMounted(load)
</script>
