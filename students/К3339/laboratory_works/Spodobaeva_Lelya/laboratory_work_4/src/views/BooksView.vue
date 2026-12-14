<script>
import libraryPage, { searchText } from '../libraryPage.js'

export default {
  mixins: [libraryPage],
  data() {
    return {
      resources: ['books', 'authors'],
      tab: 'books', query: '', authorQuery: '',
      bookHeaders: [
        { title: 'Название', key: 'title' }, { title: 'Авторы', key: 'authorNames' },
        { title: 'Издательство', key: 'publisher' }, { title: 'Год', key: 'publication_year' },
        { title: 'Раздел', key: 'section' }, { title: 'Шифр', key: 'book_code' },
        { title: 'Экземпляров в фонде', key: 'copyCount' }, { title: 'Действия', key: 'actions', sortable: false },
      ],
      authorHeaders: [
        { title: 'ФИО', key: 'full_name' }, { title: 'Действия', key: 'actions', sortable: false },
      ],
      bookFields: [
        { key: 'title', label: 'Название' }, { key: 'publisher', label: 'Издательство' },
        { key: 'publication_year', label: 'Год издания', type: 'number' },
        { key: 'section', label: 'Раздел' }, { key: 'book_code', label: 'Шифр книги' },
      ],
      dialogTitles: {
        addBook: 'Добавление книги', editBook: 'Редактирование книги', details: 'Карточка книги',
        code: 'Изменение шифра', delete: 'Удаление книги',
        addAuthor: 'Добавление автора', editAuthor: 'Редактирование автора',
      },
    }
  },
  computed: {
    books() {
      const query = searchText(this.query || '')
      return (this.lists.books || []).map((book) => ({
        ...book,
        authorNames: book.authors.map((author) => author.full_name).join(', '),
        copyCount: book.copies_by_room.reduce((total, entry) => total + entry.count, 0),
      })).filter((book) => searchText(book.title).includes(query) || searchText(book.authorNames).includes(query))
    },
    authors() {
      const query = searchText(this.authorQuery || '')
      return (this.lists.authors || []).filter((author) => searchText(author.full_name).includes(query))
    },
    editingBook() {
      return ['addBook', 'editBook'].includes(this.dialog)
    },
    confirmLabel() {
      if (this.dialog === 'details') return ''
      if (this.dialog === 'delete') return 'Удалить книгу'
      return 'Сохранить'
    },
  },
  methods: {
    openBook(book = null) {
      this.open(book ? 'editBook' : 'addBook', book, {
        title: book?.title || '', publisher: book?.publisher || '',
        publication_year: book?.publication_year ?? '', section: book?.section || '',
        book_code: book?.book_code || '', author_ids: book?.authors.map(({ id }) => id) || [],
      })
    },
    openAuthor(author = null) {
      this.open(author ? 'editAuthor' : 'addAuthor', author, { full_name: author?.full_name || '' })
    },
    submit() {
      if (this.dialog === 'addBook') return this.save('post', 'books/', this.draft, 'Книга добавлена.')
      if (this.dialog === 'addAuthor') return this.save('post', 'authors/', this.draft, 'Автор добавлен.')
      const id = this.selected.id
      if (this.dialog === 'editAuthor') return this.save('patch', 'authors/' + id + '/', this.draft, 'Автор обновлён.')
      const path = 'books/' + id + '/'
      if (this.dialog === 'delete') return this.save('delete', path, undefined, 'Книга удалена.')
      const message = this.dialog === 'code' ? 'Шифр книги изменён.' : 'Книга обновлена.'
      return this.save('patch', path, this.draft, message)
    },
  },
}
</script>

<template>
  <library-page title="Книги и авторы" v-bind="pageProps" @retry="reload" @dismiss="notice = ''">
    <template #actions>
      <v-btn v-if="tab === 'books'" class="action" color="primary" prepend-icon="mdi-plus" @click="openBook()">
        Добавить книгу
      </v-btn>
      <v-btn v-else class="action" color="primary" prepend-icon="mdi-plus" @click="openAuthor()">
        Добавить автора
      </v-btn>
    </template>

    <v-tabs v-model="tab" class="mb-4" color="primary" aria-label="Каталог">
      <v-tab value="books">Книги</v-tab>
      <v-tab value="authors">Авторы</v-tab>
    </v-tabs>

    <template v-if="tab === 'books'">
      <div class="catalog-filters">
        <v-text-field v-model="query" class="catalog-search" label="Поиск по названию или автору"
          prepend-inner-icon="mdi-magnify" variant="outlined" density="comfortable" clearable hide-details />
      </div>
      <v-data-table :headers="bookHeaders" :items="books" class="panel catalog-table rounded-lg"
        :items-per-page="10" no-data-text="Книги не найдены." aria-label="Книги">
        <template #item.actions="{ item }">
          <v-btn class="action" color="primary" variant="text" size="small" @click="open('details', item)">
            Подробнее
          </v-btn>
        </template>
      </v-data-table>
    </template>

    <template v-else>
      <div class="catalog-filters">
        <v-text-field v-model="authorQuery" class="catalog-search" label="Поиск по ФИО автора"
          prepend-inner-icon="mdi-magnify" variant="outlined" density="comfortable" clearable hide-details />
      </div>
      <v-data-table :headers="authorHeaders" :items="authors" class="panel catalog-table rounded-lg"
        :items-per-page="10" no-data-text="Авторы не найдены." aria-label="Авторы">
        <template #item.actions="{ item }">
          <v-btn class="action" color="primary" variant="text" size="small" @click="openAuthor(item)">
            Редактировать
          </v-btn>
        </template>
      </v-data-table>
    </template>
  </library-page>

  <library-dialog v-if="dialog" :key="dialog" :title="dialogTitles[dialog]" :confirm="confirmLabel"
    :danger="dialog === 'delete'" :width="dialog === 'details' ? 800 : 600"
    v-bind="dialogProps" @close="close" @submit="submit">
    <template v-if="dialog === 'details'">
      <h2 class="catalog-subhead mb-3">{{ selected.title }}</h2>
      <dl class="catalog-detail">
        <div><dt>Авторы</dt><dd>{{ selected.authorNames }}</dd></div>
        <div><dt>Издательство</dt><dd>{{ selected.publisher }}</dd></div>
        <div><dt>Год издания</dt><dd>{{ selected.publication_year }}</dd></div>
        <div><dt>Раздел</dt><dd>{{ selected.section }}</dd></div>
        <div><dt>Шифр</dt><dd>{{ selected.book_code }}</dd></div>
        <div><dt>Экземпляров в фонде</dt><dd>{{ selected.copyCount }}</dd></div>
      </dl>
      <h3 class="catalog-subhead mt-5 mb-2">Экземпляры по залам</h3>
      <ul v-if="selected.copies_by_room.length" class="pl-5">
        <li v-for="entry in selected.copies_by_room" :key="entry.room.id">{{ roomLabel(entry.room) }} — {{ entry.count }}</li>
      </ul>
      <p v-else>Залы ещё не добавлены.</p>
      <h3 class="catalog-subhead mt-5 mb-2">Инвентарные номера</h3>
      <ul v-if="selected.copies.length" class="pl-5">
        <li v-for="copy in selected.copies" :key="copy.id">
          {{ copy.inventory_number }} — {{ copy.written_off_at ? 'списан' : roomLabel(copy.current_room) }}
        </li>
      </ul>
      <p v-else>Экземпляров нет.</p>
    </template>
    <template v-else-if="editingBook">
      <v-text-field v-for="field in bookFields" :key="field.key" v-model="draft[field.key]"
        :label="field.label" :type="field.type || 'text'" :rules="[required]" required
        variant="outlined" density="comfortable" />
      <v-autocomplete v-model="draft.author_ids" :items="lists.authors" item-title="full_name" item-value="id"
        label="Авторы" multiple chips :rules="[required]" required variant="outlined" density="comfortable" />
    </template>
    <v-text-field v-else-if="dialog === 'code'" v-model="draft.book_code" label="Новый шифр"
      :rules="[required]" required variant="outlined" density="comfortable" />
    <p v-else-if="dialog === 'delete'">Удалить книгу «{{ selected.title }}»? Книги, связанные с экземплярами, защищены от удаления.</p>
    <v-text-field v-else v-model="draft.full_name" label="ФИО автора" :rules="[required]" required
      variant="outlined" density="comfortable" />
    <template v-if="dialog === 'details'" #actions>
      <v-btn class="action" color="primary" variant="text" @click="openBook(selected)">Редактировать</v-btn>
      <v-btn class="action" color="primary" variant="text"
        @click="open('code', selected, { book_code: selected.book_code })">Изменить шифр</v-btn>
      <v-btn class="action" color="error" variant="text" @click="open('delete', selected)">Удалить</v-btn>
    </template>
  </library-dialog>
</template>
