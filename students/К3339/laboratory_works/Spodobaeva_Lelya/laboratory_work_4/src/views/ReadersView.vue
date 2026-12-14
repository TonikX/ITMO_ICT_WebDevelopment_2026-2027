<script>
import libraryPage, { searchText } from '../libraryPage.js'

export default {
  mixins: [libraryPage],
  data() {
    return {
      resources: ['readers', 'rooms'],
      query: '',
      headers: [
        { title: 'ФИО', key: 'full_name' }, { title: 'Читательский билет', key: 'card_number' },
        { title: 'Зал', key: 'roomName' }, { title: 'Статус', key: 'status' },
        { title: 'Действия', key: 'actions', sortable: false },
      ],
      fields: [
        { key: 'full_name', label: 'ФИО' }, { key: 'passport_number', label: 'Номер паспорта' },
        { key: 'birth_date', label: 'Дата рождения', type: 'date' },
        { key: 'address', label: 'Адрес' }, { key: 'phone', label: 'Телефон', type: 'tel' },
      ],
      education: [
        { title: 'Начальное', value: 'primary' }, { title: 'Среднее', value: 'secondary' },
        { title: 'Высшее', value: 'higher' },
      ],
      dialogTitles: {
        add: 'Запись читателя', edit: 'Редактирование читателя', details: 'Карточка читателя',
        transfer: 'Перевод читателя', register: 'Повторная запись', reregister: 'Перерегистрация читателя',
        exclude: 'Исключение читателя', bulk: 'Массовое исключение',
      },
      confirms: {
        add: 'Записать читателя', edit: 'Сохранить', transfer: 'Перевести', register: 'Записать повторно',
        reregister: 'Перерегистрировать', exclude: 'Исключить читателя', bulk: 'Исключить просроченных',
      },
    }
  },
  computed: {
    readers() {
      const query = searchText(this.query || '')
      return (this.lists.readers || []).filter((reader) => searchText(reader.full_name).includes(query)
        || searchText(reader.card_number).includes(query)).map((reader) => ({
          ...reader, roomName: this.roomLabel(reader.current_room),
          status: reader.is_registered ? 'Зарегистрирован' : 'Исключён',
        }))
    },
    roomChoices() {
      return (this.lists.rooms || []).filter((room) => this.dialog !== 'transfer' || room.id !== this.selected.current_room?.id)
    },
    editingReader() {
      return ['add', 'edit'].includes(this.dialog)
    },
  },
  methods: {
    openReader(reader = null) {
      const draft = {
        full_name: reader?.full_name || '', passport_number: reader?.passport_number || '',
        birth_date: reader?.birth_date || '', address: reader?.address || '', phone: reader?.phone || '',
        education: reader?.education ?? null, has_degree: reader?.has_degree ?? false,
      }
      if (!reader) Object.assign(draft, { card_number: '', room: null })
      this.open(reader ? 'edit' : 'add', reader, draft)
    },
    submit() {
      if (this.dialog === 'add') return this.save('post', 'readers/', this.draft, 'Читатель записан.')
      if (this.dialog === 'bulk') {
        return this.save('post', 'readers/exclude-expired/', undefined, ({ count }) => 'Исключено читателей — ' + count + '.')
      }
      const path = 'readers/' + this.selected.id + '/'
      if (this.dialog === 'edit') return this.save('patch', path, this.draft, 'Данные читателя обновлены.')
      if (this.dialog === 'exclude') return this.save('delete', path, undefined, 'Читатель исключён.')
      const messages = {
        transfer: 'Читатель переведён.', register: 'Читатель снова записан.', reregister: 'Читатель перерегистрирован.',
      }
      return this.save('post', path + this.dialog + '/', this.draft, messages[this.dialog])
    },
  },
}
</script>

<template>
  <library-page title="Читатели" v-bind="pageProps" @retry="reload" @dismiss="notice = ''">
    <template #actions>
      <v-btn class="action" color="error" variant="outlined" @click="open('bulk')">Массовое исключение</v-btn>
      <v-btn class="action" color="primary" prepend-icon="mdi-plus" @click="openReader()">Записать читателя</v-btn>
    </template>
    <div class="catalog-filters">
      <v-text-field v-model="query" class="catalog-search" label="Поиск по ФИО или номеру билета"
        prepend-inner-icon="mdi-magnify" variant="outlined" density="comfortable" clearable hide-details />
    </div>
    <v-data-table :headers="headers" :items="readers" class="catalog-table rounded-lg"
      :items-per-page="10" no-data-text="Читатели не найдены." aria-label="Читатели">
      <template #item.status="{ item }">
        <v-chip :color="item.is_registered ? 'primary' : 'secondary'" size="small">{{ item.status }}</v-chip>
      </template>
      <template #item.actions="{ item }">
        <v-btn class="action" color="primary" variant="text" size="small" @click="open('details', item)">
          Подробнее
        </v-btn>
      </template>
    </v-data-table>
  </library-page>

  <library-dialog v-if="dialog" :key="dialog" :title="dialogTitles[dialog]" :confirm="confirms[dialog]"
    :danger="['exclude', 'bulk'].includes(dialog)" :width="dialog === 'details' ? 840 : 620"
    v-bind="dialogProps" @close="close" @submit="submit">
    <template v-if="dialog === 'details'">
      <h2 class="catalog-subhead mb-3">{{ selected.full_name }}</h2>
      <dl class="catalog-detail">
        <div><dt>Читательский билет</dt><dd>{{ selected.card_number }}</dd></div>
        <div><dt>Дата рождения</dt><dd>{{ formatDate(selected.birth_date) }}</dd></div>
        <div><dt>Номер паспорта</dt><dd>{{ selected.passport_number }}</dd></div>
        <div><dt>Адрес</dt><dd>{{ selected.address }}</dd></div>
        <div><dt>Телефон</dt><dd>{{ selected.phone }}</dd></div>
        <div><dt>Образование</dt><dd>{{ education.find(({ value }) => value === selected.education)?.title || '—' }}</dd></div>
        <div><dt>Учёная степень</dt><dd>{{ selected.has_degree ? 'Есть' : 'Нет' }}</dd></div>
        <div><dt>Читальный зал</dt><dd>{{ roomLabel(selected.current_room) }}</dd></div>
        <div><dt>Статус</dt><dd>{{ selected.status }}</dd></div>
        <div><dt>Последняя перерегистрация</dt><dd>{{ formatDate(selected.last_reregistered_at) }}</dd></div>
      </dl>
      <h3 class="catalog-subhead mt-5 mb-2">Действующие выдачи</h3>
      <ul v-if="selected.active_loans.length" class="pl-5">
        <li v-for="loan in selected.active_loans" :key="loan.id">{{ loan.book.title }} · {{ loan.inventory_number }}</li>
      </ul>
      <p v-else>Действующих выдач нет.</p>
    </template>

    <template v-else-if="editingReader">
      <v-text-field v-if="dialog === 'add'" v-model="draft.card_number" label="Номер читательского билета"
        :rules="[required]" required variant="outlined" density="comfortable" />
      <v-row dense>
        <v-col v-for="field in fields" :key="field.key" cols="12" sm="6">
          <v-text-field v-model="draft[field.key]" :label="field.label" :type="field.type || 'text'"
            :rules="[required]" required variant="outlined" density="comfortable" />
        </v-col>
        <v-col cols="12" sm="6">
          <v-select v-model="draft.education" :items="education" label="Образование" :rules="[required]" required
            variant="outlined" density="comfortable" />
        </v-col>
      </v-row>
      <v-autocomplete v-if="dialog === 'add'" v-model="draft.room" :items="roomChoices" :item-title="roomLabel"
        item-value="id" label="Читальный зал" :rules="[required]" required variant="outlined" density="comfortable" />
      <v-checkbox v-model="draft.has_degree" label="Есть учёная степень" density="comfortable" hide-details />
    </template>

    <template v-else-if="dialog === 'transfer' || dialog === 'register'">
      <p class="mb-4">{{ readerLabel(selected) }}</p>
      <v-autocomplete v-model="draft.room" :items="roomChoices" :item-title="roomLabel" item-value="id"
        :label="dialog === 'transfer' ? 'Новый зал' : 'Читальный зал'" :rules="[required]" required
        variant="outlined" density="comfortable" />
    </template>
    <v-text-field v-else-if="dialog === 'reregister'" v-model="draft.card_number" label="Новый номер читательского билета"
      :rules="[required]" required variant="outlined" density="comfortable" />
    <p v-else-if="dialog === 'exclude'">Исключить читателя «{{ selected.full_name }}»? Данные и история сохранятся.</p>
    <p v-else>Исключить читателей, у которых с последней записи или перерегистрации прошло больше года?</p>

    <template v-if="dialog === 'details'" #actions>
      <v-btn class="action" color="primary" variant="text" @click="openReader(selected)">Редактировать</v-btn>
      <template v-if="selected.is_registered">
        <v-btn class="action" color="primary" variant="text" @click="open('transfer', selected, { room: null })">Перевести</v-btn>
        <v-btn class="action" color="primary" variant="text"
          @click="open('reregister', selected, { card_number: '' })">Перерегистрировать</v-btn>
        <v-btn class="action" color="error" variant="text" @click="open('exclude', selected)">Исключить</v-btn>
      </template>
      <v-btn v-else class="action" color="primary" variant="text"
        @click="open('register', selected, { room: null })">Записать повторно</v-btn>
    </template>
  </library-dialog>
</template>
