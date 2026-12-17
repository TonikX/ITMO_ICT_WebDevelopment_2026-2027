<template>
  <v-container class="py-6" fluid style="max-width: 1400px">
    <PageHeader title="Экземпляры книг" subtitle="Приём в фонд, перенос в другой зал, списание">
      <v-btn-toggle v-model="statusFilter" mandatory density="compact" variant="outlined" color="primary">
        <v-btn value="available">В фонде</v-btn>
        <v-btn value="written_off">Списанные</v-btn>
        <v-btn value="all">Все</v-btn>
      </v-btn-toggle>
      <v-text-field v-model="search" prepend-inner-icon="mdi-magnify" label="Поиск" hide-details density="compact" style="max-width: 240px" />
      <v-btn color="primary" prepend-icon="mdi-book-plus" @click="receive.start()">Принять в фонд</v-btn>
    </PageHeader>

    <v-card>
      <v-data-table :headers="headers" :items="rows" :search="search" :loading="loading" items-per-page="25">
        <template #item.bookText="{ item }">
          <router-link :to="`/books/${item.book}`">{{ item.bookText }}</router-link>
        </template>
        <template #item.state="{ item }">
          <v-chip v-if="item.status === 'written_off'" size="small" color="grey" variant="tonal">
            Списан {{ formatDate(item.write_off_date) }} ({{ titleOf(WRITE_OFF_REASONS, item.write_off_reason) }})
          </v-chip>
          <v-chip v-else-if="item.onLoan" size="small" color="warning" variant="tonal">На руках</v-chip>
          <v-chip v-else size="small" color="success" variant="tonal">В фонде</v-chip>
        </template>
        <template #item.received_date="{ item }">{{ formatDate(item.received_date) }}</template>
        <template #item.actions="{ item }">
          <div class="d-flex justify-end ga-1">
            <v-btn icon="mdi-history" size="small" variant="text" title="История залов" @click="showHistory(item)" />
            <template v-if="item.status === 'available'">
              <v-btn icon="mdi-pencil" size="small" variant="text" title="Изменить" @click="openEdit(item)" />
              <v-btn icon="mdi-swap-horizontal" size="small" variant="text" title="Перенести в другой зал" @click="openMove(item)" />
              <v-btn icon="mdi-delete-clock" size="small" variant="text" color="error" title="Списать" @click="openWriteOff(item)" />
            </template>
          </div>
        </template>
      </v-data-table>
    </v-card>

    <!-- POST /api/copies/ — принять книгу в фонд -->
    <FormDialog v-model="receive.open.value" title="Принять экземпляр в фонд" submit-text="Принять" :loading="receive.loading.value" :error="receive.error.value" @submit="saveReceive">
      <v-autocomplete v-model="receive.data.value.book" :items="bookItems" label="Книга" :rules="[required]" :error-messages="receive.errors.value.book" />
      <v-text-field v-model="receive.data.value.inventory_number" label="Инвентарный номер" :rules="[required]" :error-messages="receive.errors.value.inventory_number" />
      <v-select v-model="receive.data.value.current_room" :items="roomItems" label="Зал" :rules="[required]" :error-messages="receive.errors.value.current_room" />
      <v-text-field v-model="receive.data.value.received_date" label="Дата поступления" type="date" :error-messages="receive.errors.value.received_date" />
    </FormDialog>

    <!-- PATCH /api/copies/{id}/ -->
    <FormDialog v-model="edit.open.value" title="Изменить экземпляр" :subtitle="selected?.bookText" :loading="edit.loading.value" :error="edit.error.value" @submit="saveEdit">
      <v-text-field v-model="edit.data.value.inventory_number" label="Инвентарный номер" :rules="[required]" :error-messages="edit.errors.value.inventory_number" />
      <v-text-field v-model="edit.data.value.received_date" label="Дата поступления" type="date" :rules="[required]" :error-messages="edit.errors.value.received_date" />
    </FormDialog>

    <!-- POST /api/copies/{id}/move/ -->
    <FormDialog v-model="move.open.value" title="Перерегистрировать в другом зале" :subtitle="selected && `${selected.inventory_number} — ${selected.bookText}`" submit-text="Перенести" :loading="move.loading.value" :error="move.error.value" @submit="saveMove">
      <v-text-field :model-value="selected && library.roomTitle(selected.current_room)" label="Текущий зал" disabled />
      <v-select v-model="move.data.value.room" :items="roomItems.filter((r) => r.value !== selected?.current_room)" label="Новый зал" :rules="[required]" :error-messages="move.errors.value.room" />
    </FormDialog>

    <!-- POST /api/copies/{id}/write-off/ -->
    <FormDialog v-model="writeOff.open.value" title="Списать экземпляр" :subtitle="selected && `${selected.inventory_number} — ${selected.bookText}`" submit-text="Списать" :loading="writeOff.loading.value" :error="writeOff.error.value" @submit="saveWriteOff">
      <v-alert v-if="selected?.onLoan" type="warning" variant="tonal" density="compact" class="mb-4">
        Экземпляр сейчас на руках у читателя — выдача будет закрыта.
      </v-alert>
      <v-radio-group v-model="writeOff.data.value.reason" :rules="[required]" :error-messages="writeOff.errors.value.reason">
        <v-radio v-for="r in WRITE_OFF_REASONS" :key="r.value" :label="r.title" :value="r.value" />
      </v-radio-group>
    </FormDialog>

    <HistoryDialog v-model="historyDialog" :title="selected && `${selected.inventory_number} — ${selected.bookText}`" :url="historyUrl" />
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import PageHeader from '@/components/PageHeader.vue'
import FormDialog from '@/components/FormDialog.vue'
import HistoryDialog from '@/components/HistoryDialog.vue'
import http from '@/api/http'
import { required, useForm } from '@/composables/useForm'
import { useLibraryStore } from '@/stores/library'
import { useNotifyStore } from '@/stores/notify'
import { WRITE_OFF_REASONS, formatDate, titleOf, today } from '@/utils/format'

const library = useLibraryStore()
const notify = useNotifyStore()
const route = useRoute()

const loading = ref(true)
const search = ref('')
const statusFilter = ref('available')
const copies = ref([])
const activeLoans = ref([])

const headers = [
  { title: 'Инв. номер', key: 'inventory_number' },
  { title: 'Книга', key: 'bookText' },
  { title: 'Зал', key: 'roomText' },
  { title: 'Состояние', key: 'state', sortable: false },
  { title: 'Поступил', key: 'received_date' },
  { title: '', key: 'actions', sortable: false, align: 'end' },
]

const rows = computed(() => {
  const onLoan = new Set(activeLoans.value.map((l) => l.book_copy))
  return copies.value
    .filter((c) => statusFilter.value === 'all' || c.status === statusFilter.value)
    .map((c) => ({
      ...c,
      bookText: library.bookTitle(c.book),
      roomText: library.roomTitle(c.current_room),
      onLoan: onLoan.has(c.id),
    }))
})

const bookItems = computed(() => library.books.map((b) => ({ value: b.id, title: `${b.title} (${b.cipher})` })))
const roomItems = computed(() => library.rooms.map((r) => ({ value: r.id, title: library.roomTitle(r.id) })))

async function load() {
  loading.value = true
  try {
    const [c, l] = await Promise.all([
      http.get('/api/copies/'),
      http.get('/api/loans/', { params: { active: 1 } }),
      library.loadAll(['books', 'rooms']),
    ])
    copies.value = c.data
    activeLoans.value = l.data
  } catch (e) {
    notify.error(e)
  } finally {
    loading.value = false
  }
}

const selected = ref(null)

const receive = useForm(() => ({ book: null, inventory_number: '', current_room: null, received_date: today() }))
async function saveReceive() {
  if (await receive.submit((d) => http.post('/api/copies/', d), 'Экземпляр принят в фонд')) load()
}

const edit = useForm(() => ({ inventory_number: '', received_date: '' }))
function openEdit(item) {
  selected.value = item
  edit.start({ inventory_number: item.inventory_number, received_date: item.received_date }, item.id)
}
async function saveEdit() {
  if (await edit.submit((d) => http.patch(`/api/copies/${selected.value.id}/`, d), 'Экземпляр изменён')) load()
}

const move = useForm(() => ({ room: null }))
function openMove(item) {
  selected.value = item
  move.start()
}
async function saveMove() {
  if (await move.submit((d) => http.post(`/api/copies/${selected.value.id}/move/`, d), 'Экземпляр перенесён')) load()
}

const writeOff = useForm(() => ({ reason: 'old' }))
function openWriteOff(item) {
  selected.value = item
  writeOff.start()
}
async function saveWriteOff() {
  if (await writeOff.submit((d) => http.post(`/api/copies/${selected.value.id}/write-off/`, d), 'Экземпляр списан')) load()
}

const historyDialog = ref(false)
const historyUrl = ref('')
function showHistory(item) {
  selected.value = item
  historyUrl.value = `/api/copies/${item.id}/history/`
  historyDialog.value = true
}

onMounted(async () => {
  await load()
  if (route.query.new) receive.start()
})
</script>
