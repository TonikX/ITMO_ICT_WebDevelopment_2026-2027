<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { list, messageForError, save } from '../api.js'
import { dateTime, filterLoans, nameOf, statuses } from '../library.js'
import DataTable from '../components/DataTable.vue'
import FormDialog from '../components/FormDialog.vue'

const props = defineProps({ issue: Boolean })
const readers = ref([])
const books = ref([])
const copies = ref([])
const loans = ref([])
const busy = ref(false)
const error = ref('')
const notice = ref('')
const inputError = ref('')
const route = useRoute()
const dialog = ref(null)
const readerId = ref('')
const bookId = ref('')
const copyId = ref('')
const issueTime = ref('')
const readerFilter = ref('')
const bookFilter = ref('')
const copyFilter = ref('')
const loanStatus = ref(['active', 'returned', 'lost'].includes(route.query.status) ? route.query.status : '')
const from = ref('')
const to = ref('')
const availableCopies = computed(() => copies.value.filter(copy => copy.book === bookId.value && copy.is_available))
const readerOptions = computed(() => readers.value.filter(reader => reader.is_active))
const availableBooks = computed(() => {
  const availableIds = new Set(copies.value.filter(copy => copy.is_available).map(copy => copy.book))
  return books.value.filter(book => availableIds.has(book.id))
})
const filtered = computed(() => filterLoans(loans.value, {
  reader: readerFilter.value, book: bookFilter.value, copy: copyFilter.value,
  status: loanStatus.value, from: from.value, to: to.value,
}))
const columns = [
  { key: 'reader_name', label: 'Читатель' },
  { key: 'book_title', label: 'Книга' },
  { key: 'inventory_number', label: 'Инвентарный номер' },
  { key: 'hall_name', label: 'Читальный зал' },
  { key: 'issued_at', label: 'Выдано (UTC)', display: row => dateTime(row.issued_at) },
  { key: 'returned_at', label: 'Возврат (UTC)', display: row => dateTime(row.returned_at) },
  { key: 'closed_at', label: 'Завершено (UTC)', display: row => dateTime(row.closed_at) },
  { key: 'status', label: 'Статус', display: row => statuses[row.status] || row.status },
]

// datetime-local показывает местное время без часового пояса.
// Для max приводим текущий момент к той же форме местного времени.
function localDateTimeValue(date = new Date()) {
  const localDate = new Date(date.getTime() - date.getTimezoneOffset() * 60_000)
  return localDate.toISOString().slice(0, 19)
}

async function load() {
  error.value = ''
  busy.value = true
  try {
    if (props.issue) {
      const [readerRows, bookRows, copyRows] = await Promise.all(['readers/', 'books/', 'copies/'].map(list))
      readers.value = readerRows
      books.value = bookRows
      copies.value = copyRows
    } else {
      loans.value = await list('loans/')
    }
  } catch (problem) {
    error.value = messageForError(problem)
  } finally {
    busy.value = false
  }
}

function confirmIssue() {
  inputError.value = ''
  const reader = readerOptions.value.find(item => item.id === readerId.value)
  const copy = availableCopies.value.find(item => item.id === copyId.value)
  if (!reader || !copy) {
    inputError.value = 'Выберите активного читателя и доступный экземпляр.'
    return
  }

  // datetime-local хранит местное время. Date разбирает его в локальной зоне,
  // а toISOString() переводит полученный момент в UTC для API.
  const explicitTime = issueTime.value ? new Date(issueTime.value) : null
  if (explicitTime && (Number.isNaN(explicitTime.valueOf()) || explicitTime > new Date())) {
    inputError.value = 'Укажите дату и время не позже текущего момента.'
    return
  }
  const body = { reader: reader.id, book_copy: copy.id }
  if (explicitTime) body.issue_time = explicitTime.toISOString()
  dialog.value = {
    title: 'Подтверждение выдачи',
    problem: nameOf(reader) + ' · ' + copy.book_title + ' · ' + copy.inventory_number
      + (explicitTime ? ' · ' + dateTime(body.issue_time) + ' (UTC)' : '. Сервер укажет текущее время.'),
    button: 'Оформить выдачу',
    task: () => save('post', 'loans/', body),
    type: 'issue',
  }
}

function openLoan(loan) {
  dialog.value = { type: 'details', loan }
}

function closeLoan(loan, action) {
  const lost = action === 'lost'
  dialog.value = {
    title: lost ? 'Подтвердите потерю' : 'Подтвердите возврат',
    problem: lost ? 'Выдача завершится, а экземпляр будет списан с сохранением истории.' : 'Сервер зафиксирует дату возврата и освободит экземпляр.',
    button: lost ? 'Оформить потерю' : 'Оформить возврат',
    task: () => save('post', 'loans/' + loan.id + '/' + action + '/'),
    type: action,
  }
}

async function saved(record) {
  notice.value = props.issue ? 'Выдача оформлена: ' + dateTime(record?.issued_at) + ' (UTC).' : 'Выдача обновлена.'
  if (props.issue) {
    copyId.value = ''
    issueTime.value = ''
  }
  await load()
}

onMounted(load)
</script>

<template>
  <h1>{{ issue ? 'Выдача экземпляра' : 'Выдачи и возврат' }}</h1>
  <p class="subtitle">{{ issue ? 'Выберите читателя, книгу и физический экземпляр' : 'Текущие и завершённые выдачи' }}</p>
  <v-progress-linear v-if="busy" indeterminate color="primary" />
  <v-alert v-if="error" type="error" variant="tonal" class="error">{{ error }}</v-alert>
  <v-alert v-if="notice" type="success" variant="tonal" class="mb-4">{{ notice }}</v-alert>
  <v-btn v-if="error" variant="tonal" class="mb-4" @click="load">Обновить</v-btn>
  <v-card v-if="issue && !error" class="panel">
    <form @submit.prevent="confirmIssue" @input="inputError = ''">
      <v-alert v-if="inputError" type="error" variant="tonal" class="error">{{ inputError }}</v-alert>
      <fieldset :disabled="busy" class="cols" style="border: 0">
        <label class="field">Читатель<select id="issue-reader" v-model="readerId" required>
          <option value="">Выберите читателя</option>
          <option v-for="reader in readerOptions" :key="reader.id" :value="reader.id">{{ reader.ticket_number }} · {{ nameOf(reader) }}</option>
        </select></label>
        <label class="field">Книга<select id="issue-book" v-model="bookId" required @change="copyId = ''">
          <option value="">Выберите книгу</option>
          <option v-for="book in availableBooks" :key="book.id" :value="book.id">{{ book.cipher }} · {{ book.title }}</option>
        </select></label>
        <label class="field">Экземпляр<select id="issue-copy" v-model="copyId" :disabled="!bookId" required>
          <option value="">Выберите экземпляр</option>
          <option v-for="copy in availableCopies" :key="copy.id" :value="copy.id">{{ copy.inventory_number }} · {{ copy.hall_name }}</option>
        </select></label>
        <label class="field">Дата и время (местное)<input v-model="issueTime" type="datetime-local" step="1" :max="localDateTimeValue()"></label>
      </fieldset>
      <p class="mt-3">Время вводится по часовому поясу компьютера и отправляется серверу в UTC. Пустое поле оставляет текущее время сервера.</p>
      <v-alert v-if="!busy && !availableBooks.length" type="info" variant="tonal" class="mt-4">Доступных экземпляров пока нет.</v-alert>
      <v-alert v-if="!busy && !readerOptions.length" type="info" variant="tonal" class="mt-4">Активных читателей пока нет.</v-alert>
      <v-btn type="submit" class="mt-4" color="primary" :disabled="busy || !readerId || !copyId">Продолжить</v-btn>
    </form>
  </v-card>
  <v-card v-if="!issue && !error" class="panel">
    <div class="toolbar">
      <label class="field">Читатель<input v-model="readerFilter" type="search"></label>
      <label class="field">Книга<input v-model="bookFilter" type="search"></label>
      <label class="field">Инвентарный номер<input v-model="copyFilter" type="search"></label>
      <label class="field">Статус<select v-model="loanStatus"><option value="">Все</option><option value="active">Активна</option><option value="returned">Возвращена</option><option value="lost">Потеря</option></select></label>
      <label class="field">Выдача с<input v-model="from" type="date" :max="to || undefined"></label>
      <label class="field">Выдача по<input v-model="to" type="date" :min="from || undefined"></label>
    </div>
    <DataTable :rows="filtered" :columns="columns" action="Подробнее" @select="openLoan" />
  </v-card>
  <dialog aria-labelledby="loan-details-title" v-if="dialog?.type === 'details'" :ref="node => { if (node && !node.open) node.showModal() }" @cancel.prevent="dialog = null">
    <h2 id="loan-details-title">{{ dialog.loan.book_title }}</h2>
    <dl class="details">
      <template v-for="column in columns" :key="column.key">
        <dt>{{ column.label }}</dt>
        <dd>{{ column.display ? column.display(dialog.loan) : dialog.loan[column.key] }}</dd>
      </template>
    </dl>
    <div class="toolbar">
      <template v-if="dialog.loan.status === 'active'">
        <v-btn color="primary" @click="closeLoan(dialog.loan, 'return')">Оформить возврат</v-btn>
        <v-btn color="error" variant="tonal" @click="closeLoan(dialog.loan, 'lost')">Оформить потерю</v-btn>
      </template>
      <v-btn variant="text" @click="dialog = null">Закрыть</v-btn>
    </div>
  </dialog>
  <FormDialog v-else-if="dialog" :key="dialog.type" v-bind="dialog" @close="dialog = null" @saved="saved" />
</template>
