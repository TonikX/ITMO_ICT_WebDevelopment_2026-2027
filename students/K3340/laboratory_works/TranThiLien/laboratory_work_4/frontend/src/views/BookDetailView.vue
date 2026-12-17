<template>
  <v-container class="py-6" style="max-width: 1200px">
    <v-btn variant="text" prepend-icon="mdi-arrow-left" to="/books" class="mb-2">Все книги</v-btn>
    <v-progress-linear v-if="!book" indeterminate />

    <template v-else>
      <PageHeader :title="book.title" :subtitle="book.authors.map((a) => a.full_name).join(', ')">
        <v-btn color="primary" prepend-icon="mdi-book-plus" @click="receive.start()">Принять экземпляр</v-btn>
      </PageHeader>

      <v-row>
        <v-col cols="12" md="4">
          <v-card>
            <v-card-title>Издание</v-card-title>
            <v-list density="compact">
              <v-list-item title="Шифр" :subtitle="book.cipher" />
              <v-list-item title="Издательство" :subtitle="book.publisher.name" />
              <v-list-item title="Год издания" :subtitle="String(book.publication_year)" />
              <v-list-item title="Раздел" :subtitle="book.section.name" />
              <v-list-item title="Экземпляров в фонде" :subtitle="String(book.copies_in_fund)" />
            </v-list>
          </v-card>
        </v-col>

        <!-- GET /api/books/{id}/full/ — вложенные экземпляры (1:N) -->
        <v-col cols="12" md="8">
          <v-card>
            <v-card-title>Экземпляры</v-card-title>
            <v-table density="comfortable">
              <thead>
                <tr><th>Инв. номер</th><th>Зал</th><th>Статус</th><th>Поступил</th></tr>
              </thead>
              <tbody>
                <tr v-for="c in book.copies" :key="c.id">
                  <td>{{ c.inventory_number }}</td>
                  <td>{{ c.current_room }}</td>
                  <td>
                    <v-chip size="small" :color="c.status === 'В фонде' ? 'success' : 'grey'" variant="tonal">{{ c.status }}</v-chip>
                  </td>
                  <td>{{ formatDate(c.received_date) }}</td>
                </tr>
                <tr v-if="!book.copies.length"><td colspan="4" class="text-medium-emphasis">Экземпляров нет</td></tr>
              </tbody>
            </v-table>
          </v-card>
        </v-col>
      </v-row>
    </template>

    <FormDialog
      v-model="receive.open.value"
      title="Принять экземпляр в фонд"
      :subtitle="book?.title"
      submit-text="Принять"
      :loading="receive.loading.value"
      :error="receive.error.value"
      @submit="saveCopy"
    >
      <v-text-field v-model="receive.data.value.inventory_number" label="Инвентарный номер" :rules="[required]" :error-messages="receive.errors.value.inventory_number" />
      <v-select v-model="receive.data.value.current_room" :items="roomItems" label="Зал" :rules="[required]" :error-messages="receive.errors.value.current_room" />
      <v-text-field v-model="receive.data.value.received_date" label="Дата поступления" type="date" :error-messages="receive.errors.value.received_date" />
    </FormDialog>
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import FormDialog from '@/components/FormDialog.vue'
import http from '@/api/http'
import { required, useForm } from '@/composables/useForm'
import { useLibraryStore } from '@/stores/library'
import { useNotifyStore } from '@/stores/notify'
import { formatDate, today } from '@/utils/format'

const props = defineProps({ id: { type: String, required: true } })
const library = useLibraryStore()
const notify = useNotifyStore()
const book = ref(null)

const roomItems = computed(() => library.rooms.map((r) => ({ value: r.id, title: library.roomTitle(r.id) })))

async function load() {
  try {
    book.value = (await http.get(`/api/books/${props.id}/full/`)).data
  } catch (e) {
    notify.error(e)
  }
}

const receive = useForm(() => ({ inventory_number: '', current_room: null, received_date: today() }))
async function saveCopy() {
  const ok = await receive.submit(
    (data) => http.post('/api/copies/', { ...data, book: Number(props.id) }),
    'Экземпляр принят в фонд',
  )
  if (ok) load()
}

onMounted(() => {
  load()
  library.load('rooms').catch(notify.error)
})
</script>
