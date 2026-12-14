<script>
import libraryPage, { indexById, openCopyIds } from '../libraryPage.js'

export default {
  mixins: [libraryPage],
  data() {
    return {
      resources: ['loans', 'readers', 'copies', 'books'],
      filter: 'all',
      statuses: [
        { title: 'Все выдачи', value: 'all' }, { title: 'Действующие', value: 'open' },
        { title: 'Завершённые', value: 'closed' },
      ],
      headers: [
        { title: 'Читатель', key: 'readerName' }, { title: 'Книга', key: 'title' },
        { title: 'Экземпляр', key: 'inventory_number' }, { title: 'Дата выдачи', key: 'issued_at' },
        { title: 'Статус', key: 'status' }, { title: 'Действия', key: 'actions', sortable: false },
      ],
    }
  },
  computed: {
    booksById() {
      return indexById(this.lists.books || [])
    },
    loans() {
      const readers = indexById(this.lists.readers || [])
      return (this.lists.loans || []).filter((loan) => this.filter === 'all'
        || (this.filter === 'closed' ? Boolean(loan.closed_at) : !loan.closed_at)).map((loan) => ({
          ...loan, readerName: this.readerLabel(readers.get(loan.reader)), title: loan.book.title,
          status: !loan.closed_at ? 'Действует' : loan.close_reason === 'lost' ? 'Утерян' : 'Возвращён',
          color: !loan.closed_at ? 'warning' : loan.close_reason === 'lost' ? 'error' : 'primary',
        }))
    },
    registeredReaders() {
      return (this.lists.readers || []).filter((reader) => reader.is_registered)
    },
    availableCopies() {
      const loanIds = openCopyIds(this.lists.loans || [])
      return (this.lists.copies || []).filter((copy) => copy.current_room && !copy.written_off_at && !loanIds.has(copy.id))
    },
  },
  methods: {
    availableCopyLabel(copy) {
      return [copy.inventory_number, this.booksById.get(copy.book)?.title, this.roomLabel(copy.current_room)].join(' · ')
    },
    submit() {
      if (this.dialog === 'issue') return this.save('post', 'loans/', this.draft, 'Выдача оформлена.')
      return this.save('post', 'loans/' + this.selected.id + '/return/', undefined, 'Возврат оформлен.')
    },
  },
}
</script>

<template>
  <library-page title="Выдача и возврат" v-bind="pageProps" @retry="reload" @dismiss="notice = ''">
    <template #actions>
      <v-btn class="action" color="primary" prepend-icon="mdi-plus"
        @click="open('issue', null, { reader: null, copy: null })">Новая выдача</v-btn>
    </template>
    <div class="catalog-filters">
      <v-select v-model="filter" :items="statuses" class="catalog-search" label="Статус выдачи"
        variant="outlined" density="comfortable" hide-details />
    </div>
    <v-data-table :headers="headers" :items="loans" class="catalog-table rounded-lg"
      :items-per-page="10" no-data-text="Выдачи не найдены." aria-label="Выдачи">
      <template #item.issued_at="{ item }">{{ formatDate(item.issued_at) }}</template>
      <template #item.status="{ item }"><v-chip :color="item.color" size="small">{{ item.status }}</v-chip></template>
      <template #item.actions="{ item }">
        <v-btn v-if="!item.closed_at" class="action" color="primary" variant="text" size="small"
          @click="open('return', item)">Оформить возврат</v-btn>
        <span v-else>—</span>
      </template>
    </v-data-table>
  </library-page>

  <library-dialog v-if="dialog" :key="dialog" :title="dialog === 'issue' ? 'Новая выдача' : 'Оформление возврата'"
    :confirm="dialog === 'issue' ? 'Выдать экземпляр' : 'Подтвердить возврат'"
    v-bind="dialogProps" @close="close" @submit="submit">
    <template v-if="dialog === 'issue'">
      <v-autocomplete v-model="draft.reader" :items="registeredReaders" :item-title="readerLabel" item-value="id"
        label="Читатель" no-data-text="Зарегистрированные читатели не найдены." :rules="[required]" required
        variant="outlined" density="comfortable" />
      <v-autocomplete v-model="draft.copy" :items="availableCopies" :item-title="availableCopyLabel" item-value="id"
        label="Доступный экземпляр" no-data-text="Доступные экземпляры не найдены." :rules="[required]" required
        variant="outlined" density="comfortable" />
    </template>
    <p v-else>Подтвердить возврат экземпляра {{ selected.inventory_number }} книги «{{ selected.title }}»?</p>
  </library-dialog>
</template>
