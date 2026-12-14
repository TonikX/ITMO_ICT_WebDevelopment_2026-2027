<script>
import libraryPage, { copyStatus, indexById, openCopyIds } from '../libraryPage.js'

export default {
  mixins: [libraryPage],
  data() {
    return {
      resources: ['rooms', 'copies', 'books', 'loans'],
      headers: [
        { title: 'Номер', key: 'room_number' }, { title: 'Название', key: 'name' },
        { title: 'Вместимость', key: 'capacity' }, { title: 'Действия', key: 'actions', sortable: false },
      ],
      fields: [
        { key: 'room_number', label: 'Номер зала' },
        { key: 'name', label: 'Название зала' },
        { key: 'capacity', label: 'Вместимость', type: 'number' },
      ],
      dialogTitles: { add: 'Добавление зала', edit: 'Редактирование зала', details: 'Карточка читального зала' },
    }
  },
  computed: {
    roomCopies() {
      const books = indexById(this.lists.books || [])
      const loanIds = openCopyIds(this.lists.loans || [])
      return (this.lists.copies || []).filter((copy) => copy.current_room?.id === this.selected?.id)
        .map((copy) => ({ ...copy, title: books.get(copy.book)?.title, status: copyStatus(copy, loanIds) }))
    },
  },
  methods: {
    openRoom(room = null) {
      this.open(room ? 'edit' : 'add', room, {
        room_number: room?.room_number || '', name: room?.name || '', capacity: room?.capacity ?? '',
      })
    },
    submit() {
      if (this.selected) return this.save('patch', 'rooms/' + this.selected.id + '/', this.draft, 'Зал обновлён.')
      return this.save('post', 'rooms/', this.draft, 'Зал добавлен.')
    },
  },
}
</script>

<template>
  <library-page title="Читальные залы" v-bind="pageProps" @retry="reload" @dismiss="notice = ''">
    <template #actions>
      <v-btn class="action" color="primary" prepend-icon="mdi-plus" @click="openRoom()">Добавить зал</v-btn>
    </template>
    <v-data-table :headers="headers" :items="lists.rooms" class="catalog-table rounded-lg"
      :items-per-page="10" no-data-text="Залы не найдены." aria-label="Читальные залы">
      <template #item.actions="{ item }">
        <v-btn class="action" color="primary" variant="text" size="small" @click="open('details', item)">
          Подробнее
        </v-btn>
      </template>
    </v-data-table>
  </library-page>

  <library-dialog v-if="dialog" :key="dialog" :title="dialogTitles[dialog]" :confirm="dialog === 'details' ? '' : 'Сохранить'"
    :width="dialog === 'details' ? 760 : 600" v-bind="dialogProps" @close="close" @submit="submit">
    <template v-if="dialog === 'details'">
      <h2 class="catalog-subhead mb-3">{{ roomLabel(selected) }}</h2>
      <dl class="catalog-detail">
        <div><dt>Вместимость</dt><dd>{{ selected.capacity }}</dd></div>
        <div><dt>Закреплено читателей</dt><dd>{{ selected.readers.length }}</dd></div>
        <div><dt>Экземпляров в фонде</dt><dd>{{ roomCopies.length }}</dd></div>
      </dl>
      <h3 class="catalog-subhead mt-5 mb-2">Закреплённые читатели</h3>
      <ul v-if="selected.readers.length" class="pl-5">
        <li v-for="reader in selected.readers" :key="reader.id">{{ readerLabel(reader) }}</li>
      </ul>
      <p v-else>Закреплённых читателей нет.</p>
      <h3 class="catalog-subhead mt-5 mb-2">Экземпляры книг</h3>
      <ul v-if="roomCopies.length" class="pl-5">
        <li v-for="copy in roomCopies" :key="copy.id">
          {{ copy.inventory_number }} · {{ copy.title }}
          <v-chip :color="copy.status.color" size="small" class="ma-1">{{ copy.status.text }}</v-chip>
        </li>
      </ul>
      <p v-else>Экземпляров нет.</p>
    </template>
    <template v-else>
      <v-text-field v-for="field in fields" :key="field.key" v-model="draft[field.key]"
        :label="field.label" :type="field.type || 'text'" :rules="[required]" required
        variant="outlined" density="comfortable" />
    </template>
    <template v-if="dialog === 'details'" #actions>
      <v-btn class="action" color="primary" variant="text" @click="openRoom(selected)">Редактировать</v-btn>
    </template>
  </library-dialog>
</template>
