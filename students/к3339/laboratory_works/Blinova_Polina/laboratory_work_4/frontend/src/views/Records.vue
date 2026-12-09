<script setup>
import { computed, nextTick, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { get, list, messageForError, save } from '../api.js'
import { dateTime, education, matches, nameOf, statuses, text } from '../library.js'
import { hallField, resources, ticketField } from '../resources.js'
import DataTable from '../components/DataTable.vue'
import FormDialog from '../components/FormDialog.vue'

const props = defineProps({ resource: { type: String, required: true } })
const resource = props.resource
const route = useRoute()
const router = useRouter()
const config = resources[resource]
const endpoint = resource + '/'
const rows = ref([])
const options = ref({})
const query = ref('')
const filter = ref('')
const busy = ref(false)
const opening = ref(false)
const error = ref('')
const detailError = ref('')
const notice = ref('')
const selected = ref(null)
const detailsHeading = ref(null)
const related = ref({})
const form = ref(null)
const filters = resource === 'copies'
  ? ['available', 'issued', 'written_off'].map(value => [value, statuses[value]])
  : resource === 'readers' ? [['active', 'Активные'], ['inactive', 'Исключённые']] : []
const filtered = computed(() => rows.value.filter(row => {
  const status = resource === 'readers' ? (row.is_active ? 'active' : 'inactive') : row.status
  return (!filter.value || filter.value === status) && matches(query.value, ...config.search(row))
}))

const col = (key, label, display) => ({ key, label, display })
const loanCols = [
  col('reader_name', 'Читатель'), col('book_title', 'Книга'), col('inventory_number', 'Экземпляр'),
  col('issued_at', 'Выдано (UTC)', row => dateTime(row.issued_at)),
  col('returned_at', 'Возврат (UTC)', row => dateTime(row.returned_at)),
  col('status', 'Статус', row => statuses[row.status] || row.status),
]
const eventCols = [
  col('event_date', 'Дата (UTC)', row => dateTime(row.event_date)),
  col('event_type', 'Событие', row => statuses[row.event_type] || row.event_type_display || row.event_type),
  col('from_hall_name', 'Из зала'), col('to_hall_name', 'В зал'),
]
const title = computed(() => {
  const row = selected.value
  return row ? ({ halls: row.name, readers: nameOf(row), books: row.title, copies: row.inventory_number })[resource] : ''
})
const fieldValues = computed(() => {
  const row = selected.value
  if (!row) return []
  const fields = config.fields.map(field => [field.label, field.key === 'education'
    ? education.find(option => option.value === row.education)?.label : row[field.key]])
  if (resource === 'readers') fields.unshift(
    ['Читательский билет', row.ticket_number], ['Зал', row.hall_name], ['Активен', row.is_active],
    ['Регистрация', row.registered_at], ['Перерегистрация', row.re_registered_at], ['Исключение', row.deactivated_at],
  )
  if (resource === 'copies') fields.push(['Книга', row.book_title], ['Зал', row.hall_name],
    ['Статус', statuses[row.status]], ['Поступление', row.received_at], ['Списание', row.written_off_at], ['Причина списания', row.write_off_reason])
  if (resource === 'books') fields.push(['В фонде', row.total_copies], ['Доступно', row.available_copies])
  return fields
})
const relatedCounts = computed(() => {
  const countByHall = resource === 'books'
  const copies = countByHall ? selected.value?.copies : related.value.copies
  const counts = new Map()
  for (const copy of copies || []) {
    if (copy.status === 'written_off') continue
    const id = countByHall ? copy.hall : copy.book
    const label = countByHall ? copy.hall_name : copy.book_title
    const entry = counts.get(id) || { id, label, total: 0, available: 0 }
    entry.total += 1
    entry.available += Number(Boolean(copy.is_available))
    counts.set(id, entry)
  }
  return [...counts.values()]
})

async function load() {
  error.value = ''
  busy.value = true
  try {
    rows.value = await list(endpoint)
    if (resource === 'readers' || resource === 'copies') {
      options.value.halls = (await list('halls/')).map(hall => ({ value: hall.id, label: hall.hall_number + ' · ' + hall.name }))
    }
    if (resource === 'copies') {
      options.value.books = (await list('books/')).map(book => ({ value: book.id, label: book.cipher + ' · ' + book.title }))
    }
  } catch (problem) {
    error.value = messageForError(problem)
  } finally {
    busy.value = false
  }
}

let selection = 0
function closeDetails() {
  selection += 1
  selected.value = null
  detailError.value = ''
  opening.value = false
}
async function inspect(row) {
  const current = ++selection
  opening.value = true
  detailError.value = ''
  selected.value = null
  const path = endpoint + row.id + '/'
  const nested = {
    halls: { readers: 'readers/', copies: 'books/' },
    readers: { events: 'history/', active: 'books/' },
    copies: { events: 'history/' },
  }[resource] || {}
  try {
    const requests = Object.entries(nested).map(async ([name, suffix]) => [name, await list(path + suffix)])
    const [main, extra] = await Promise.all([get(path), Promise.all(requests)])
    if (current !== selection) return
    selected.value = main
    related.value = Object.fromEntries(extra)
    await nextTick()
    detailsHeading.value?.focus()
  } catch (problem) {
    if (current === selection) detailError.value = messageForError(problem)
  } finally {
    if (current === selection) opening.value = false
  }
}
function create(initial = {}) {
  const returnToIntake = resource === 'books' && route.query.intake === '1'
  form.value = {
    title: config.add, fields: config.createFields || config.fields, initial,
    async task(body) {
      const record = await save('post', endpoint, body)
      return returnToIntake ? { intakeBook: record.id } : record
    },
  }
}
function edit() {
  const row = selected.value
  form.value = { title: 'Редактировать · ' + config.singular, fields: config.fields, initial: row, task: body => save('patch', endpoint + row.id + '/', body) }
}
function operation(action) {
  const row = selected.value
  const path = action === 'deactivate_old' ? 'readers/' : endpoint + row.id + '/'
  const optionalTicket = { ...ticketField, required: false, omitEmpty: true }
  const actions = {
    transfer: { title: 'Перевод в другой зал', fields: [{ ...hallField, options: options.value.halls?.filter(hall => hall.value !== row?.hall) }] },
    renumber: { title: 'Изменить инвентарный номер', fields: config.fields, initial: row },
    reregister: { title: 'Перерегистрировать читателя', fields: [optionalTicket], problem: 'Оставьте поле пустым, чтобы сохранить текущий билет.' },
    reactivate: { title: 'Повторная запись читателя', fields: [{ ...hallField, required: false, omitEmpty: true }, optionalTicket] },
    deactivate: { title: 'Исключить читателя', problem: 'Читатель сможет вернуть ранее выданные экземпляры. История будет сохранена.', button: 'Исключить' },
    deactivate_old: { title: 'Массовое исключение', problem: 'Будут исключены активные читатели, записавшиеся более календарного года назад и не прошедшие перерегистрацию.', button: 'Подтвердить исключение' },
    write_off: { title: 'Списать экземпляр', fields: [{ key: 'reason', label: 'Причина списания', required: true, max: 300 }], problem: 'Экземпляр покинет фонд. Запись и история сохранятся.', button: 'Подтвердить списание' },
  }
  form.value = { ...actions[action], task: body => save('post', path + action + '/', body) }
}
async function saved(record) {
  if (record?.intakeBook) {
    await router.replace({ path: '/copies', query: { book: record.intakeBook } })
    return
  }
  notice.value = record?.deactivated_count === undefined ? 'Операция выполнена.' : 'Исключено читателей: ' + record.deactivated_count + '.'
  await load()
  if (selected.value) await inspect(selected.value)
}
onMounted(async () => {
  await load()
  if (error.value) return
  if (resource === 'books' && route.query.intake === '1') create()
  if (resource === 'copies' && route.query.book) {
    const book = Number(route.query.book)
    await router.replace('/copies')
    if (options.value.books.some(option => option.value === book)) create({ book })
  }
})
</script>

<template>
  <h1 class="mb-5">{{ config.title }}</h1>
  <v-progress-linear v-if="busy || opening" indeterminate color="primary" />
  <v-alert v-if="error" type="error" variant="tonal" class="error">{{ error }}</v-alert>
  <v-alert v-if="detailError" type="error" variant="tonal" class="error">{{ detailError }}</v-alert>
  <v-alert v-if="notice" type="success" variant="tonal" class="mb-4">{{ notice }}</v-alert>
  <v-btn v-if="error" variant="tonal" class="mb-4" @click="load">Обновить</v-btn>
  <v-card v-if="selected" class="panel">
    <div class="toolbar">
      <h2 ref="detailsHeading" tabindex="-1" class="ma-0">{{ title }}</h2>
      <v-btn variant="text" size="small" @click="closeDetails">Закрыть карточку</v-btn>
    </div>
    <dl class="details">
      <template v-for="[label, value] in fieldValues" :key="label"><dt>{{ label }}</dt><dd>{{ text(value) }}</dd></template>
    </dl>
    <div class="toolbar">
      <v-btn v-if="resource !== 'copies' && (resource !== 'readers' || selected.is_active)" color="primary" variant="tonal" @click="edit">Редактировать</v-btn>
      <template v-if="resource === 'readers' && selected.is_active">
        <v-btn variant="tonal" @click="operation('transfer')">Перевести</v-btn>
        <v-btn variant="tonal" @click="operation('reregister')">Перерегистрировать</v-btn>
        <v-btn color="error" variant="tonal" @click="operation('deactivate')">Исключить</v-btn>
      </template>
      <v-btn v-if="resource === 'readers' && !selected.is_active" variant="tonal" @click="operation('reactivate')">Записать повторно</v-btn>
      <template v-if="resource === 'copies' && selected.status !== 'written_off'">
        <v-btn variant="tonal" @click="operation('renumber')">Изменить инвентарный номер</v-btn>
        <template v-if="selected.is_available">
          <v-btn variant="tonal" @click="operation('transfer')">Переместить</v-btn>
          <v-btn color="error" variant="tonal" @click="operation('write_off')">Списать</v-btn>
        </template>
      </template>
    </div>
    <template v-if="resource === 'halls'">
      <h2>Закреплённые читатели</h2>
      <DataTable :rows="related.readers || []" :columns="[col('ticket_number', 'Билет'), col('name', 'ФИО', nameOf)]" />
      <h2>Фонд зала</h2>
      <DataTable :rows="relatedCounts" :columns="[col('label', 'Книга'), col('total', 'Экземпляры')]" />
    </template>
    <template v-if="resource === 'readers'">
      <h2>Закреплённые книги</h2><DataTable :rows="related.active || []" :columns="loanCols" />
      <h2>История выдач</h2><DataTable :rows="selected.loans || []" :columns="loanCols" />
    </template>
    <template v-if="resource === 'books'">
      <h2>Распределение фонда по залам</h2>
      <DataTable :rows="relatedCounts" :columns="[col('label', 'Зал'), col('total', 'В фонде'), col('available', 'Доступно')]" />
      <h2>Физические экземпляры</h2>
      <DataTable :rows="selected.copies || []" :columns="[col('inventory_number', 'Номер'), col('hall_name', 'Зал'), col('status', 'Статус', row => statuses[row.status])]" />
      <h2>Выдачи книги</h2><DataTable :rows="selected.loans || []" :columns="loanCols" />
    </template>
    <template v-if="resource === 'readers' || resource === 'copies'">
      <h2>Журнал событий</h2>
      <DataTable :rows="related.events || []" :columns="eventCols" />
    </template>
  </v-card>
  <v-card v-if="!error" class="panel">
    <div class="toolbar">
      <label class="field">Поиск<input v-model="query" type="search"></label>
      <label v-if="filters.length" class="field">Статус<select v-model="filter">
        <option value="">Все</option><option v-for="[value, label] in filters" :key="value" :value="value">{{ label }}</option>
      </select></label>
      <v-btn color="primary" :disabled="busy" @click="create()">{{ config.add }}</v-btn>
      <RouterLink v-if="resource === 'copies'" :to="{ path: '/books', query: { intake: '1' } }">Добавить книгу в каталог</RouterLink>
      <v-btn v-if="resource === 'readers'" color="error" variant="tonal" :disabled="busy" @click="operation('deactivate_old')">Массовое исключение</v-btn>
    </div>
    <DataTable :rows="filtered" :columns="config.columns" action="Открыть" :empty="query || filter ? 'Записей по этому запросу нет.' : 'Записей пока нет.'" @select="inspect" />
  </v-card>
  <FormDialog v-if="form" v-bind="form" :options="options" @close="form = null" @saved="saved" />
</template>
