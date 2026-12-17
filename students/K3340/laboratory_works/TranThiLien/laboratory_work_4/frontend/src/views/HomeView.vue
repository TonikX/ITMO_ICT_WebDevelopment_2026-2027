<template>
  <v-container class="py-6">
    <PageHeader :title="`Здравствуйте, ${auth.displayName}!`" subtitle="Состояние библиотеки на сегодня" />

    <v-row>
      <v-col v-for="card in cards" :key="card.title" cols="12" sm="6" md="4" lg="2">
        <v-card :to="card.to" class="h-100" variant="elevated">
          <v-card-text>
            <v-icon :color="card.color" size="28">{{ card.icon }}</v-icon>
            <div class="text-h4 font-weight-bold mt-2">
              <v-progress-circular v-if="loading" indeterminate size="24" width="2" />
              <span v-else>{{ card.value }}</span>
            </div>
            <div class="text-body-2 text-medium-emphasis">{{ card.title }}</div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <v-row class="mt-2">
      <v-col cols="12" md="6">
        <v-card>
          <v-card-title>Быстрые действия</v-card-title>
          <v-list>
            <v-list-item to="/readers?new=1" prepend-icon="mdi-account-plus" title="Записать нового читателя" />
            <v-list-item to="/loans?new=1" prepend-icon="mdi-book-arrow-right" title="Выдать книгу читателю" />
            <v-list-item to="/copies?new=1" prepend-icon="mdi-book-plus" title="Принять книгу в фонд" />
            <v-list-item to="/readers/expired" prepend-icon="mdi-account-clock" title="Исключить не прошедших перерегистрацию" />
            <v-list-item to="/report" prepend-icon="mdi-calendar-month" title="Отчёт о работе за месяц" />
          </v-list>
        </v-card>
      </v-col>
      <v-col cols="12" md="6">
        <v-card>
          <v-card-title>Читальные залы</v-card-title>
          <v-table density="comfortable">
            <thead>
              <tr><th>Зал</th><th class="text-right">Экземпляров</th><th class="text-right">Читателей</th></tr>
            </thead>
            <tbody>
              <tr v-for="row in roomRows" :key="row.id">
                <td>{{ row.title }}</td>
                <td class="text-right">{{ row.copies }}</td>
                <td class="text-right">{{ row.readers }} / {{ row.capacity }}</td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import http from '@/api/http'
import { useAuthStore } from '@/stores/auth'
import { useNotifyStore } from '@/stores/notify'
import { useLibraryStore } from '@/stores/library'

const auth = useAuthStore()
const notify = useNotifyStore()
const library = useLibraryStore()

const loading = ref(true)
const copies = ref([])
const readers = ref([])
const loans = ref([])
const overdue = ref(0)

const fund = computed(() => copies.value.filter((c) => c.status === 'available'))

const cards = computed(() => [
  { title: 'Читателей', value: readers.value.length, icon: 'mdi-account-group', color: 'primary', to: '/readers' },
  { title: 'Книг (изданий)', value: library.books.length, icon: 'mdi-book-open-variant', color: 'secondary', to: '/books' },
  { title: 'Экземпляров в фонде', value: fund.value.length, icon: 'mdi-barcode', color: 'info', to: '/copies' },
  { title: 'Книг на руках', value: loans.value.length, icon: 'mdi-book-arrow-right', color: 'success', to: '/loans' },
  { title: 'Взяты > месяца назад', value: overdue.value, icon: 'mdi-clock-alert', color: 'warning', to: '/analytics' },
  { title: 'Читальных залов', value: library.rooms.length, icon: 'mdi-door-open', color: 'accent', to: '/rooms' },
])

const roomRows = computed(() =>
  library.rooms.map((room) => ({
    id: room.id,
    title: `Зал ${room.room_number} «${room.name}»`,
    capacity: room.capacity,
    copies: fund.value.filter((c) => c.current_room === room.id).length,
    readers: readers.value.filter((r) => r.current_room === room.id).length,
  })),
)

onMounted(async () => {
  try {
    const [c, r, l, o] = await Promise.all([
      http.get('/api/copies/'),
      http.get('/api/readers/', { params: { status: 'active' } }),
      http.get('/api/loans/', { params: { active: 1 } }),
      http.get('/api/analytics/overdue-readers/'),
      library.loadAll(['rooms', 'books']),
    ])
    copies.value = c.data
    readers.value = r.data
    loans.value = l.data
    overdue.value = o.data.count
  } catch (e) {
    notify.error(e)
  } finally {
    loading.value = false
  }
})
</script>
