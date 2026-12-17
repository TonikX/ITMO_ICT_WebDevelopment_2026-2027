<template>
  <v-container class="py-6" fluid style="max-width: 1400px">
    <PageHeader title="Книги" subtitle="Издания библиотеки. Шифр меняется при переклассификации">
      <v-text-field
        v-model="search"
        prepend-inner-icon="mdi-magnify"
        label="Название, автор, шифр"
        hide-details
        density="compact"
        style="max-width: 280px"
      />
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreate">Добавить книгу</v-btn>
    </PageHeader>

    <v-card>
      <v-data-table :headers="headers" :items="rows" :search="search" :loading="loading" items-per-page="25">
        <template #item.title="{ item }">
          <router-link :to="`/books/${item.id}`" class="font-weight-medium">{{ item.title }}</router-link>
        </template>
        <template #item.cipher="{ item }">
          <v-chip size="small" variant="tonal" label>{{ item.cipher }}</v-chip>
        </template>
        <template #item.actions="{ item }">
          <div class="d-flex justify-end ga-1">
            <v-btn icon="mdi-eye" size="small" variant="text" title="Подробнее" :to="`/books/${item.id}`" />
            <v-btn icon="mdi-pencil" size="small" variant="text" title="Изменить / переклассифицировать" @click="openEdit(item)" />
            <v-btn icon="mdi-delete" size="small" variant="text" color="error" title="Удалить" @click="askDelete(item)" />
          </div>
        </template>
      </v-data-table>
    </v-card>

    <FormDialog
      v-model="form.open.value"
      :title="form.editingId.value ? 'Изменить книгу' : 'Новая книга'"
      :loading="form.loading.value"
      :error="form.error.value"
      width="640"
      @submit="save"
    >
      <BookFields :form="form" />
    </FormDialog>

    <ConfirmDialog
      v-model="deleteDialog"
      :text="`Удалить книгу «${toDelete?.title}»? Книгу, у которой есть экземпляры, удалить нельзя.`"
      confirm-text="Удалить"
      :loading="deleting"
      @confirm="remove"
    />
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import FormDialog from '@/components/FormDialog.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import BookFields from '@/components/BookFields.vue'
import http from '@/api/http'
import { useForm } from '@/composables/useForm'
import { useLibraryStore } from '@/stores/library'
import { useNotifyStore } from '@/stores/notify'

const library = useLibraryStore()
const notify = useNotifyStore()
const loading = ref(true)
const search = ref('')

const headers = [
  { title: 'Название', key: 'title' },
  { title: 'Авторы', key: 'authorsText' },
  { title: 'Издательство', key: 'publisherText' },
  { title: 'Раздел', key: 'sectionText' },
  { title: 'Год', key: 'publication_year', align: 'end' },
  { title: 'Шифр', key: 'cipher' },
  { title: '', key: 'actions', sortable: false, align: 'end' },
]

const rows = computed(() =>
  library.books.map((book) => ({
    ...book,
    authorsText: library.authorNames(book.authors),
    publisherText: library.byId('publishers', book.publisher)?.name || '—',
    sectionText: library.byId('sections', book.section)?.name || '—',
  })),
)

const form = useForm(() => ({
  title: '', publisher: null, section: null, publication_year: new Date().getFullYear(), cipher: '', authors: [],
}))

function openCreate() {
  form.start()
}
function openEdit(book) {
  const { id, title, publisher, section, publication_year, cipher, authors } = book
  form.start({ title, publisher, section, publication_year, cipher, authors: [...authors] }, id)
}

async function save() {
  const id = form.editingId.value
  const ok = await form.submit(
    (data) => (id ? http.put(`/api/books/${id}/`, data) : http.post('/api/books/', data)),
    id ? 'Книга изменена' : 'Книга добавлена',
  )
  if (ok) library.load('books')
}

const deleteDialog = ref(false)
const toDelete = ref(null)
const deleting = ref(false)
function askDelete(item) {
  toDelete.value = item
  deleteDialog.value = true
}
async function remove() {
  deleting.value = true
  try {
    await http.delete(`/api/books/${toDelete.value.id}/`)
    notify.success('Книга удалена')
    library.load('books')
    deleteDialog.value = false
  } catch (e) {
    notify.error(e)
  } finally {
    deleting.value = false
  }
}

onMounted(async () => {
  try {
    await library.loadAll(['books', 'authors', 'publishers', 'sections'])
  } catch (e) {
    notify.error(e)
  } finally {
    loading.value = false
  }
})
</script>
