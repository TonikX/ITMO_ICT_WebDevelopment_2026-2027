<template>
  <v-container class="py-6" style="max-width: 1200px">
    <v-btn variant="text" prepend-icon="mdi-arrow-left" to="/readers" class="mb-2">Все читатели</v-btn>
    <v-progress-linear v-if="!reader" indeterminate />

    <template v-else>
      <PageHeader :title="reader.full_name" :subtitle="`Читательский билет ${reader.ticket_number}`">
        <template v-if="reader.status === 'active'">
          <v-btn variant="tonal" prepend-icon="mdi-book-arrow-right" :to="`/loans?new=1&reader=${reader.id}`">Выдать книгу</v-btn>
          <v-menu>
            <template #activator="{ props: menuProps }">
              <v-btn v-bind="menuProps" color="primary" append-icon="mdi-chevron-down">Операции</v-btn>
            </template>
            <v-list density="compact">
              <v-list-item prepend-icon="mdi-pencil" title="Изменить данные" @click="ops.openEdit(reader)" />
              <v-list-item prepend-icon="mdi-swap-horizontal" title="Перевести в другой зал" @click="ops.openMove(reader)" />
              <v-list-item prepend-icon="mdi-card-account-details" title="Перерегистрация" @click="ops.openReregister(reader)" />
              <v-list-item prepend-icon="mdi-account-remove" title="Выписать" base-color="error" @click="ops.openExclude(reader)" />
            </v-list>
          </v-menu>
        </template>
        <v-chip v-else color="grey" variant="tonal">Исключён {{ formatDate(reader.exclusion_date) }}</v-chip>
      </PageHeader>

      <v-row>
        <v-col cols="12" md="4">
          <v-card>
            <v-card-title>Данные читателя</v-card-title>
            <v-list density="compact">
              <v-list-item title="Зал" :subtitle="library.roomTitle(reader.current_room)" />
              <v-list-item title="Паспорт" :subtitle="reader.passport_number" />
              <v-list-item title="Дата рождения" :subtitle="formatDate(reader.birth_date)" />
              <v-list-item title="Адрес" :subtitle="reader.address" />
              <v-list-item title="Телефон" :subtitle="reader.phone" />
              <v-list-item title="Образование" :subtitle="titleOf(EDUCATION, reader.education) + (reader.has_academic_degree ? ', учёная степень' : '')" />
              <v-list-item title="Записан" :subtitle="formatDate(reader.registration_date)" />
              <v-list-item title="Перерегистрация" :subtitle="formatDate(reader.reregistration_date)" />
            </v-list>
          </v-card>
        </v-col>

        <v-col cols="12" md="8">
          <!-- GET /api/readers/{id}/books/ — запрос 1: книги, закреплённые за читателем -->
          <v-card class="mb-6">
            <v-card-title>Книги на руках</v-card-title>
            <v-table density="comfortable">
              <thead>
                <tr><th>Книга</th><th>Инв. номер</th><th>Зал</th><th>Выдана</th><th></th></tr>
              </thead>
              <tbody>
                <tr v-for="loan in books" :key="loan.id">
                  <td><router-link :to="`/books/${loan.book.id}`">{{ loan.book.title }}</router-link></td>
                  <td>{{ loan.inventory_number }}</td>
                  <td>{{ loan.room }}</td>
                  <td>{{ formatDate(loan.loan_date) }}</td>
                  <td class="text-right">
                    <v-btn size="small" variant="tonal" color="success" :loading="returning === loan.id" @click="returnBook(loan)">Вернуть</v-btn>
                  </td>
                </tr>
                <tr v-if="!books.length"><td colspan="5" class="text-medium-emphasis">Книг на руках нет</td></tr>
              </tbody>
            </v-table>
          </v-card>

          <!-- GET /api/readers/{id}/history/ -->
          <v-card>
            <v-card-title>История залов</v-card-title>
            <v-card-text>
              <v-timeline density="compact" side="end" truncate-line="both">
                <v-timeline-item v-for="h in history" :key="h.id" :dot-color="h.end_date ? 'grey' : 'success'" size="small">
                  <div class="font-weight-medium">{{ h.room }}</div>
                  <div class="text-body-2 text-medium-emphasis">
                    {{ formatDate(h.start_date) }} — {{ h.end_date ? formatDate(h.end_date) : 'по настоящее время' }}
                  </div>
                </v-timeline-item>
              </v-timeline>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </template>

    <ReaderOperations ref="ops" @changed="load" />
  </v-container>
</template>

<script setup>
import { onMounted, ref, watch } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import ReaderOperations from '@/components/ReaderOperations.vue'
import http from '@/api/http'
import { useLibraryStore } from '@/stores/library'
import { useNotifyStore } from '@/stores/notify'
import { EDUCATION, formatDate, titleOf, today } from '@/utils/format'

const props = defineProps({ id: { type: String, required: true } })
const library = useLibraryStore()
const notify = useNotifyStore()
const ops = ref(null)

const reader = ref(null)
const books = ref([])
const history = ref([])
const returning = ref(null)

async function load() {
  try {
    const [r, b, h] = await Promise.all([
      http.get(`/api/readers/${props.id}/`),
      http.get(`/api/readers/${props.id}/books/`),
      http.get(`/api/readers/${props.id}/history/`),
      library.load('rooms'),
    ])
    reader.value = r.data
    books.value = b.data
    history.value = h.data
  } catch (e) {
    notify.error(e)
  }
}

// PATCH /api/loans/{id}/ {"return_date": "..."} — возврат книги
async function returnBook(loan) {
  returning.value = loan.id
  try {
    await http.patch(`/api/loans/${loan.id}/`, { return_date: today() })
    notify.success(`Книга «${loan.book.title}» возвращена`)
    load()
  } catch (e) {
    notify.error(e)
  } finally {
    returning.value = null
  }
}

onMounted(load)
watch(() => props.id, load)
</script>
