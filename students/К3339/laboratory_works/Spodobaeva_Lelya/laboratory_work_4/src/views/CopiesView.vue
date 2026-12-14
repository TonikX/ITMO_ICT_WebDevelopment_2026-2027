<script>
import libraryPage, { copyStatus, indexById, openCopyIds } from '../libraryPage.js'

export default {
  mixins: [libraryPage],
  data() {
    return {
      resources: ['copies', 'books', 'rooms', 'loans'],
      bookFilter: null, roomFilter: null, statusFilter: null,
      statuses: ['В фонде', 'Выдан', 'Списан', 'Без зала'],
      headers: [
        { title: 'Инвентарный номер', key: 'inventory_number' }, { title: 'Книга', key: 'title' },
        { title: 'Текущий зал', key: 'roomName' }, { title: 'Статус', key: 'statusText' },
        { title: 'Действия', key: 'actions', sortable: false },
      ],
      dialogTitles: { receive: 'Приём экземпляра', move: 'Перевод экземпляра', 'write-off': 'Списание экземпляра' },
      confirms: { receive: 'Принять в фонд', move: 'Перевести', 'write-off': 'Списать экземпляр' },
    }
  },
  computed: {
    copies() {
      const loanIds = openCopyIds(this.lists.loans || [])
      const books = indexById(this.lists.books || [])
      return (this.lists.copies || []).map((copy) => {
        const status = copyStatus(copy, loanIds)
        return {
          ...copy, title: books.get(copy.book)?.title || '—', roomName: this.roomLabel(copy.current_room),
          statusText: status.text, statusColor: status.color,
        }
      }).filter((copy) => (!this.bookFilter || copy.book === this.bookFilter)
        && (!this.roomFilter || copy.current_room?.id === this.roomFilter)
        && (!this.statusFilter || copy.statusText === this.statusFilter))
    },
    roomChoices() {
      return (this.lists.rooms || []).filter((room) => room.id !== this.selected?.current_room?.id)
    },
  },
  methods: {
    submit() {
      if (this.dialog === 'receive') return this.save('post', 'copies/', this.draft, 'Экземпляр принят в фонд.')
      const message = this.dialog === 'move' ? 'Экземпляр переведён.' : 'Экземпляр списан.'
      return this.save('post', 'copies/' + this.selected.id + '/' + this.dialog + '/', this.draft, message)
    },
  },
}
</script>

<template>
  <library-page title="Экземпляры" v-bind="pageProps" @retry="reload" @dismiss="notice = ''">
    <template #actions>
      <v-btn class="action" color="primary" prepend-icon="mdi-plus"
        @click="open('receive', null, { book: null, room: null, inventory_number: '' })">Принять экземпляр</v-btn>
    </template>
    <div class="catalog-filters">
      <v-autocomplete v-model="bookFilter" :items="lists.books" :item-title="bookLabel" item-value="id"
        label="Книга" variant="outlined" density="comfortable" clearable hide-details />
      <v-select v-model="roomFilter" :items="lists.rooms" :item-title="roomLabel" item-value="id"
        label="Зал" variant="outlined" density="comfortable" clearable hide-details />
      <v-select v-model="statusFilter" :items="statuses" label="Статус экземпляра"
        variant="outlined" density="comfortable" clearable hide-details />
    </div>
    <v-data-table :headers="headers" :items="copies" class="catalog-table rounded-lg"
      :items-per-page="10" no-data-text="Экземпляры не найдены." aria-label="Экземпляры">
      <template #item.statusText="{ item }">
        <v-chip :color="item.statusColor" size="small">{{ item.statusText }}</v-chip>
      </template>
      <template #item.actions="{ item }">
        <div v-if="item.current_room && !item.written_off_at" class="catalog-actions">
          <v-btn class="action" color="primary" variant="text" size="small"
            @click="open('move', item, { room: null })">Перевести</v-btn>
          <v-btn class="action" color="error" variant="text" size="small"
            @click="open('write-off', item, { reason: '', lost: false })">Списать</v-btn>
        </div>
        <span v-else>—</span>
      </template>
    </v-data-table>
  </library-page>

  <library-dialog v-if="dialog" :key="dialog" :title="dialogTitles[dialog]" :confirm="confirms[dialog]"
    v-bind="dialogProps" :danger="dialog === 'write-off'" @close="close" @submit="submit">
    <p v-if="selected" class="mb-4">{{ selected.inventory_number }} · {{ selected.title }}</p>
    <template v-if="dialog === 'receive'">
      <v-autocomplete v-model="draft.book" :items="lists.books" :item-title="bookLabel" item-value="id"
        label="Книга" :rules="[required]" required variant="outlined" density="comfortable" />
      <v-text-field v-model="draft.inventory_number" label="Инвентарный номер" :rules="[required]" required
        variant="outlined" density="comfortable" />
    </template>
    <v-autocomplete v-if="dialog !== 'write-off'" v-model="draft.room" :items="roomChoices"
      :item-title="roomLabel" item-value="id" :label="dialog === 'move' ? 'Новый зал' : 'Зал'"
      :rules="[required]" required variant="outlined" density="comfortable" />
    <template v-else>
      <v-text-field v-model="draft.reason" label="Причина списания" :rules="[required]" required
        variant="outlined" density="comfortable" />
      <v-checkbox v-model="draft.lost" label="Экземпляр утерян" density="comfortable" hide-details />
    </template>
  </library-dialog>
</template>
