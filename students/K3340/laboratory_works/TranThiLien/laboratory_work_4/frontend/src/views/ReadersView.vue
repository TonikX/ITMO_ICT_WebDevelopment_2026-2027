<template>
  <v-container class="py-6" fluid style="max-width: 1400px">
    <PageHeader title="Читатели" subtitle="Запись, перевод в другой зал, перерегистрация и выписка">
      <v-btn-toggle v-model="statusFilter" mandatory density="compact" variant="outlined" color="primary">
        <v-btn value="active">Активные</v-btn>
        <v-btn value="excluded">Исключённые</v-btn>
        <v-btn value="">Все</v-btn>
      </v-btn-toggle>
      <v-select v-model="roomFilter" :items="roomItems" label="Зал" clearable hide-details density="compact" style="max-width: 260px" />
      <v-text-field v-model="search" prepend-inner-icon="mdi-magnify" label="ФИО, билет, телефон" hide-details density="compact" style="max-width: 240px" />
      <v-btn color="primary" prepend-icon="mdi-account-plus" @click="ops.openCreate()">Записать читателя</v-btn>
    </PageHeader>

    <v-card>
      <v-data-table :headers="headers" :items="rows" :search="search" :loading="loading" items-per-page="25">
        <template #item.full_name="{ item }">
          <router-link :to="`/readers/${item.id}`" class="font-weight-medium">{{ item.full_name }}</router-link>
          <v-icon v-if="item.has_academic_degree" size="small" color="secondary" class="ml-1" title="Учёная степень">mdi-school</v-icon>
        </template>
        <template #item.education="{ item }">{{ titleOf(EDUCATION, item.education) }}</template>
        <template #item.registration_date="{ item }">{{ formatDate(item.registration_date) }}</template>
        <template #item.status="{ item }">
          <v-chip size="small" variant="tonal" :color="item.status === 'active' ? 'success' : 'grey'">
            {{ item.status === 'active' ? 'Активен' : `Исключён ${formatDate(item.exclusion_date)}` }}
          </v-chip>
        </template>
        <template #item.actions="{ item }">
          <div v-if="item.status === 'active'" class="d-flex justify-end ga-1">
            <v-btn icon="mdi-pencil" size="small" variant="text" title="Изменить данные" @click="ops.openEdit(item)" />
            <v-btn icon="mdi-swap-horizontal" size="small" variant="text" title="Перевести в другой зал" @click="ops.openMove(item)" />
            <v-btn icon="mdi-card-account-details" size="small" variant="text" title="Перерегистрация" @click="ops.openReregister(item)" />
            <v-btn icon="mdi-account-remove" size="small" variant="text" color="error" title="Выписать" @click="ops.openExclude(item)" />
          </div>
        </template>
      </v-data-table>
    </v-card>

    <ReaderOperations ref="ops" @changed="load" />
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import PageHeader from '@/components/PageHeader.vue'
import ReaderOperations from '@/components/ReaderOperations.vue'
import http from '@/api/http'
import { useLibraryStore } from '@/stores/library'
import { useNotifyStore } from '@/stores/notify'
import { EDUCATION, formatDate, titleOf } from '@/utils/format'

const library = useLibraryStore()
const notify = useNotifyStore()
const route = useRoute()
const ops = ref(null)

const loading = ref(true)
const readers = ref([])
const search = ref('')
const statusFilter = ref('active')
const roomFilter = ref(null)

const headers = [
  { title: 'Билет', key: 'ticket_number' },
  { title: 'ФИО', key: 'full_name' },
  { title: 'Зал', key: 'roomText' },
  { title: 'Телефон', key: 'phone' },
  { title: 'Образование', key: 'education' },
  { title: 'Записан', key: 'registration_date' },
  { title: 'Статус', key: 'status' },
  { title: '', key: 'actions', sortable: false, align: 'end' },
]

const roomItems = computed(() => library.rooms.map((r) => ({ value: r.id, title: library.roomTitle(r.id) })))
const rows = computed(() =>
  readers.value
    .filter((r) => !roomFilter.value || r.current_room === roomFilter.value)
    .map((r) => ({ ...r, roomText: library.roomTitle(r.current_room) })),
)

async function load() {
  loading.value = true
  try {
    const params = statusFilter.value ? { status: statusFilter.value } : {}
    const [{ data }] = await Promise.all([http.get('/api/readers/', { params }), library.load('rooms')])
    readers.value = data
  } catch (e) {
    notify.error(e)
  } finally {
    loading.value = false
  }
}

watch(statusFilter, load)
onMounted(async () => {
  await load()
  if (route.query.new) ops.value.openCreate()
})
</script>
