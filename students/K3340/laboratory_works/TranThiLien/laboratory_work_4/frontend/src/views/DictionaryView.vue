<template>
  <v-container class="py-6" style="max-width: 1000px">
    <PageHeader :title="title">
      <v-text-field
        v-model="search"
        prepend-inner-icon="mdi-magnify"
        label="Поиск"
        hide-details
        density="compact"
        style="max-width: 260px"
      />
      <v-btn color="primary" prepend-icon="mdi-plus" @click="form.start()">Добавить</v-btn>
    </PageHeader>

    <v-card>
      <v-data-table :headers="headers" :items="items" :search="search" :loading="loading" items-per-page="25">
        <template #item.actions="{ item }">
          <div class="d-flex justify-end ga-1">
            <v-btn v-if="withBooks" size="small" variant="text" prepend-icon="mdi-book-multiple" @click="showBooks(item)">Книги</v-btn>
            <v-btn icon="mdi-pencil" size="small" variant="text" title="Изменить" @click="form.start(item, item.id)" />
            <v-btn icon="mdi-delete" size="small" variant="text" color="error" title="Удалить" @click="askDelete(item)" />
          </div>
        </template>
      </v-data-table>
    </v-card>

    <FormDialog
      v-model="form.open.value"
      :title="form.editingId.value ? 'Изменить запись' : 'Новая запись'"
      :subtitle="title"
      :loading="form.loading.value"
      :error="form.error.value"
      @submit="save"
    >
      <v-text-field v-model="form.data.value[field]" :label="fieldLabel" :rules="[required]" :error-messages="form.errors.value[field]" autofocus />
    </FormDialog>

    <!-- GET /api/authors/{id}/books/ — автор и его книги (M:N, обратная сторона) -->
    <v-dialog v-model="booksDialog" max-width="640">
      <v-card>
        <v-card-title class="pt-4 px-6">{{ authorBooks?.full_name }}</v-card-title>
        <v-card-subtitle class="px-6">Книги автора</v-card-subtitle>
        <v-card-text class="px-6">
          <v-progress-linear v-if="!authorBooks" indeterminate />
          <v-list v-else density="compact">
            <v-list-item
              v-for="b in authorBooks.books"
              :key="b.id"
              :to="`/books/${b.id}`"
              :title="b.title"
              :subtitle="`${b.publication_year} г., шифр ${b.cipher}`"
            />
            <div v-if="!authorBooks.books.length" class="text-medium-emphasis">Книг нет</div>
          </v-list>
        </v-card-text>
        <v-card-actions class="px-6 pb-4"><v-spacer /><v-btn @click="booksDialog = false">Закрыть</v-btn></v-card-actions>
      </v-card>
    </v-dialog>

    <ConfirmDialog
      v-model="deleteDialog"
      :text="`Удалить «${toDelete?.[field]}»? Запись, на которую ссылаются книги, удалить нельзя.`"
      confirm-text="Удалить"
      :loading="deleting"
      @confirm="remove"
    />
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import FormDialog from '@/components/FormDialog.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import http from '@/api/http'
import { required, useForm } from '@/composables/useForm'
import { useLibraryStore } from '@/stores/library'
import { useNotifyStore } from '@/stores/notify'

/** Один компонент для простых справочников: разделы, издательства, авторы */
const props = defineProps({
  resource: { type: String, required: true },   // sections | publishers | authors
  field: { type: String, required: true },      // name | full_name
  fieldLabel: { type: String, required: true },
  title: { type: String, required: true },
  withBooks: Boolean,
})

const library = useLibraryStore()
const notify = useNotifyStore()
const loading = ref(true)
const search = ref('')

const items = computed(() => library[props.resource])
const headers = computed(() => [
  { title: props.fieldLabel, key: props.field },
  { title: '', key: 'actions', sortable: false, align: 'end' },
])

const form = useForm(() => ({ [props.field]: '' }))

async function save() {
  const id = form.editingId.value
  const url = `/api/${props.resource}/`
  const ok = await form.submit(
    (data) => (id ? http.put(`${url}${id}/`, data) : http.post(url, data)),
    'Сохранено',
  )
  if (ok) library.load(props.resource)
}

const booksDialog = ref(false)
const authorBooks = ref(null)
async function showBooks(author) {
  authorBooks.value = null
  booksDialog.value = true
  try {
    authorBooks.value = (await http.get(`/api/authors/${author.id}/books/`)).data
  } catch (e) {
    notify.error(e)
    booksDialog.value = false
  }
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
    await http.delete(`/api/${props.resource}/${toDelete.value.id}/`)
    notify.success('Удалено')
    library.load(props.resource)
    deleteDialog.value = false
  } catch (e) {
    notify.error(e)
  } finally {
    deleting.value = false
  }
}

async function load() {
  loading.value = true
  search.value = ''
  try {
    await library.load(props.resource)
  } catch (e) {
    notify.error(e)
  } finally {
    loading.value = false
  }
}

onMounted(load)
// один и тот же компонент переиспользуется для разных маршрутов
watch(() => props.resource, load)
</script>
