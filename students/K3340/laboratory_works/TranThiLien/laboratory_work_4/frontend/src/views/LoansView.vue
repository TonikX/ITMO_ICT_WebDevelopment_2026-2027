<template>
  <v-container class="py-6" fluid style="max-width: 1400px">
    <PageHeader title="Выдачи книг" subtitle="Закрепление экземпляров за читателями и возврат">
      <v-btn-toggle v-model="onlyActive" mandatory density="compact" variant="outlined" color="primary">
        <v-btn :value="true">На руках</v-btn>
        <v-btn :value="false">Все</v-btn>
      </v-btn-toggle>
      <v-text-field v-model="search" prepend-inner-icon="mdi-magnify" label="Поиск" hide-details density="compact" style="max-width: 240px" />
      <v-btn color="primary" prepend-icon="mdi-book-arrow-right" @click="openIssue()">Выдать книгу</v-btn>
    </PageHeader>

    <v-card>
      <v-data-table :headers="headers" :items="rows" :search="search" :loading="loading" items-per-page="25">
        <template #item.readerText="{ item }">
          <router-link :to="`/readers/${item.reader}`">{{ item.readerText }}</router-link>
        </template>
        <template #item.loan_date="{ item }">
          {{ formatDate(item.loan_date) }}
          <v-chip v-if="item.overdue" size="x-small" color="warning" variant="tonal" class="ml-1">более месяца</v-chip>
        </template>
        <template #item.return_date="{ item }">
          <v-chip v-if="!item.return_date" size="small" color="warning" variant="tonal">На руках</v-chip>
          <span v-else>{{ formatDate(item.return_date) }}</span>
        </template>
        <template #item.actions="{ item }">
          <div class="d-flex justify-end ga-1">
            <v-btn v-if="!item.return_date" size="small" variant="tonal" color="success" @click="openReturn(item)">Вернуть</v-btn>
            <v-btn icon="mdi-delete" size="small" variant="text" color="error" title="Удалить запись" @click="askDelete(item)" />
          </div>
        </template>
      </v-data-table>
    </v-card>

    <!-- POST /api/loans/ — закрепить экземпляр за читателем -->
    <FormDialog v-model="issue.open.value" title="Выдать книгу" submit-text="Выдать" :loading="issue.loading.value" :error="issue.error.value" width="640" @submit="saveIssue">
      <v-autocomplete
        v-model="issue.data.value.reader"
        :items="readerItems"
        label="Читатель"
        :rules="[required]"
        :error-messages="issue.errors.value.reader"
      />
      <v-autocomplete
        v-model="issue.data.value.book_copy"
        :items="copyItems"
        label="Экземпляр (свободные экземпляры в фонде)"
        :rules="[required]"
        :error-messages="issue.errors.value.book_copy"
        no-data-text="Свободных экземпляров нет"
      />
      <v-text-field v-model="issue.data.value.loan_date" label="Дата выдачи" type="date" :error-messages="issue.errors.value.loan_date" />
    </FormDialog>

    <!-- PATCH /api/loans/{id}/ — возврат -->
    <FormDialog v-model="ret.open.value" title="Возврат книги" :subtitle="selected && `${selected.copyText} — ${selected.readerText}`" submit-text="Вернуть" :loading="ret.loading.value" :error="ret.error.value" @submit="saveReturn">
      <v-text-field v-model="ret.data.value.return_date" label="Дата возврата" type="date" :rules="[required]" :error-messages="ret.errors.value.return_date" />
    </FormDialog>

    <ConfirmDialog
      v-model="deleteDialog"
      text="Удалить запись о выдаче? Обычно вместо удаления оформляют возврат."
      confirm-text="Удалить"
      :loading="deleting"
      @confirm="remove"
    />
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import PageHeader from '@/components/PageHeader.vue'
import FormDialog from '@/components/FormDialog.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import http from '@/api/http'
import { required, useForm } from '@/composables/useForm'
import { useLibraryStore } from '@/stores/library'
import { useNotifyStore } from '@/stores/notify'
import { formatDate, today } from '@/utils/format'

const library = useLibraryStore()
const notify = useNotifyStore()
const route = useRoute()

const loading = ref(true)
const search = ref('')
const onlyActive = ref(true)
const loans = ref([])
const copies = ref([])
const readers = ref([])

const headers = [
  { title: 'Экземпляр', key: 'copyText' },
  { title: 'Книга', key: 'bookText' },
  { title: 'Читатель', key: 'readerText' },
  { title: 'Выдана', key: 'loan_date' },
  { title: 'Возвращена', key: 'return_date' },
  { title: '', key: 'actions', sortable: false, align: 'end' },
]

const monthAgo = computed(() => {
  const d = new Date()
  d.setMonth(d.getMonth() - 1)
  return d.toISOString().slice(0, 10)
})

const copyById = computed(() => new Map(copies.value.map((c) => [c.id, c])))
const readerById = computed(() => new Map(readers.value.map((r) => [r.id, r])))

const rows = computed(() =>
  loans.value
    .filter((l) => !onlyActive.value || !l.return_date)
    .map((l) => {
      const copy = copyById.value.get(l.book_copy)
      const reader = readerById.value.get(l.reader)
      return {
        ...l,
        copyText: copy?.inventory_number || `#${l.book_copy}`,
        bookText: copy ? library.bookTitle(copy.book) : '—',
        readerText: reader ? `${reader.full_name} (${reader.ticket_number})` : `#${l.reader}`,
        overdue: !l.return_date && l.loan_date < monthAgo.value,
      }
    }),
)

const readerItems = computed(() =>
  readers.value
    .filter((r) => r.status === 'active')
    .map((r) => ({ value: r.id, title: `${r.full_name} — билет ${r.ticket_number}` })),
)
const copyItems = computed(() => {
  const busy = new Set(loans.value.filter((l) => !l.return_date).map((l) => l.book_copy))
  return copies.value
    .filter((c) => c.status === 'available' && !busy.has(c.id))
    .map((c) => ({ value: c.id, title: `${c.inventory_number} — ${library.bookTitle(c.book)} (${library.roomTitle(c.current_room)})` }))
})

async function load() {
  loading.value = true
  try {
    const [l, c, r] = await Promise.all([
      http.get('/api/loans/'),
      http.get('/api/copies/'),
      http.get('/api/readers/'),
      library.loadAll(['books', 'rooms']),
    ])
    loans.value = l.data
    copies.value = c.data
    readers.value = r.data
  } catch (e) {
    notify.error(e)
  } finally {
    loading.value = false
  }
}

const issue = useForm(() => ({ reader: null, book_copy: null, loan_date: today() }))
function openIssue(readerId = null) {
  issue.start({ reader: readerId })
}
async function saveIssue() {
  if (await issue.submit((d) => http.post('/api/loans/', d), 'Книга выдана')) load()
}

const selected = ref(null)
const ret = useForm(() => ({ return_date: today() }))
function openReturn(item) {
  selected.value = item
  ret.start()
}
async function saveReturn() {
  if (await ret.submit((d) => http.patch(`/api/loans/${selected.value.id}/`, d), 'Книга возвращена')) load()
}

const deleteDialog = ref(false)
const deleting = ref(false)
function askDelete(item) {
  selected.value = item
  deleteDialog.value = true
}
async function remove() {
  deleting.value = true
  try {
    await http.delete(`/api/loans/${selected.value.id}/`)
    notify.success('Запись удалена')
    deleteDialog.value = false
    load()
  } catch (e) {
    notify.error(e)
  } finally {
    deleting.value = false
  }
}

onMounted(async () => {
  await load()
  if (route.query.new) openIssue(route.query.reader ? Number(route.query.reader) : null)
})
watch(onlyActive, () => (search.value = ''))
</script>
