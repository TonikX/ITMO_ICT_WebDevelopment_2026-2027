<script setup>
import { computed, ref, watch, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { Plus, Search, ChevronRight, X } from 'lucide-vue-next'
import { api, list, session } from './api'
import {
  sections,
  names,
  education,
  types,
  date,
  current,
  authors,
} from './catalog'
const confirm = window.confirm.bind(window)
const route = useRoute(),
  key = route.params.section
const [title, add, id] = sections[key]
const staff = session.user?.is_employee
const data = ref({}),
  error = ref(''),
  search = ref(''),
  status = ref(''),
  hall = ref(''),
  page = ref(1)
const lookup = ref(''),
  bookQuery = ref('')
const modal = ref(),
  selected = ref(),
  mode = ref(''),
  form = ref({}),
  details = ref([]),
  stock = ref([]),
  saving = ref(false)
const rows = computed(() => data.value[key] || [])
const find = (table, value) =>
  data.value[table]?.find((r) => r[sections[table][2]] === value)
const room = (n) => find('halls', n)?.hall_name || '—'
const book = (n) => find('books', n)?.title || '—'
const reader = (n) => find('readers', n)
const overdue = (r) =>
  data.value.overdue?.some((item) => item.loan_id === r.loan_id)
const state = (r) =>
  r.closed_at
    ? r.close_reason === 'lost'
      ? 'Утеряна'
      : 'Возвращена'
    : overdue(r)
      ? 'Просрочена'
      : 'На руках'
const columns = {
  books: ['Шифр', 'Название', 'Авторы', 'Год', 'Экз.'],
  authors: ['ФИО'],
  readers: ['Билет', 'ФИО', 'Зал', 'Регистрация'],
  loans: ['Билет', 'Читатель', 'Книга', 'Зал', 'Выдана', 'Статус'],
  movements: ['Дата', 'Операция', 'Книга', 'Откуда', 'Куда', 'Экз.'],
  halls: ['Номер', 'Название', 'Мест'],
}
function cells(r) {
  switch (key) {
    case 'books':
      return [
        r.book_cipher,
        r.title,
        authors(r),
        r.publication_year,
        r.total_copies,
      ]
    case 'authors':
      return [r.full_name]
    case 'readers':
      return [
        r.card_number,
        r.full_name,
        room(current(r)),
        r.is_registered ? 'Действует' : 'Выписан',
      ]
    case 'loans':
      return [
        reader(r.reader)?.card_number,
        r.reader_name,
        book(r.book),
        room(r.hall),
        date(r.issued_at),
        state(r),
      ]
    case 'movements':
      return [
        date(r.event_at),
        types[r.event_type],
        book(r.book),
        room(r.from_hall),
        room(r.to_hall),
        r.quantity,
      ]
    case 'halls':
      return [r.hall_number, r.hall_name, r.capacity]
  }
}
const filtered = computed(() =>
  rows.value.filter((r) => {
    if (hall.value && current(r) !== hall.value) return false
    if (
      status.value &&
      !{
        open: !r.closed_at,
        closed: !!r.closed_at,
        late: overdue(r),
        active: r.is_registered,
        inactive: !r.is_registered,
      }[status.value]
    )
      return false
    return cells(r)
      .join(' ')
      .toLowerCase()
      .includes(search.value.trim().toLowerCase())
  }),
)
watch([search, status, hall], () => (page.value = 1))
async function load() {
  error.value = ''
  const tables = new Set([
    key,
    ...({
      loans: ['books', 'readers', 'halls', 'analytics/overdue'],
      movements: ['books', 'halls'],
      readers: ['halls', 'books'],
      books: staff ? ['authors'] : [],
      halls: ['books'],
    }[key] || []),
  ])
  try {
    const pairs = await Promise.all(
      [...tables].map(async (path) => [
        path.split('/').pop(),
        await list(path + '/'),
      ]),
    )
    data.value = Object.fromEntries(pairs)
    if (['loans', 'movements'].includes(key)) data.value[key].reverse()
    if (key === 'books')
      for (const item of data.value.books)
        item.authors.sort((a, b) => a.author_order - b.author_order)
    page.value = Math.max(
      1,
      Math.min(page.value, Math.ceil(filtered.value.length / 10)),
    )
  } catch (e) {
    error.value = e.message
  }
}
onMounted(async () => {
  await load()
  if (route.query.id && find(key, +route.query.id))
    open(find(key, +route.query.id))
})
const path = computed(() => key + '/' + selected.value?.[id] + '/')
async function open(r) {
  selected.value = r
  mode.value = ''
  details.value = []
  stock.value = []
  error.value = ''
  modal.value.showModal()
  const url = path.value
  if (key === 'books' || key === 'readers') {
    const result = await api.get(url + (key === 'books' ? 'stock/' : 'books/'))
    if (url === path.value) details.value = result
  }

  if (key === 'halls') {
    if (staff) details.value = await api.get(url + 'readers/')
    for (const b of data.value.books) {
      if (!modal.value.open || url !== path.value) break
      const item = (await api.get('books/' + b.book_id + '/stock/')).find(
        (h) => h.hall_id === r.hall_id,
      )
      if (url !== path.value) return
      if (item?.copies) stock.value.push({ ...item, title: b.title })
    }
  }
}
function edit(action, row) {
  lookup.value = ''
  bookQuery.value = ''
  error.value = ''
  mode.value = action
  if (action === key && !row) selected.value = null
  form.value = row
    ? { ...row }
    : {
        event_type: 'receive',
        quantity: 1,
        author_order: (selected.value?.authors?.length || 0) + 1,
        has_degree: false,
      }
  if (action === 'confirm') form.value.card_number = selected.value.card_number
  modal.value.showModal()
}
const fields = computed(() =>
  sections[mode.value][3].filter((f) => {
    if (
      mode.value === 'readers' &&
      selected.value &&
      ['hall_id', 'card_number'].includes(f)
    )
      return false
    if (f === 'from_hall') return form.value.event_type !== 'receive'
    if (f === 'to_hall') return form.value.event_type !== 'writeoff'
    if (f === 'writeoff_reason') return form.value.event_type === 'writeoff'
    return true
  }),
)
function choices(field) {
  const query =
    field === 'reader' ? lookup.value : field === 'book' ? bookQuery.value : ''
  return options.value[field].filter(
    ([value, text]) =>
      form.value[field] === value ||
      text.toLowerCase().includes(query.toLowerCase()),
  )
}
const options = computed(() => {
  const d = data.value
  const halls = d.halls?.map((h) => [h.hall_id, h.hall_name])
  return {
    hall: halls,
    hall_id: halls,
    from_hall: halls,
    to_hall: halls,
    reader: d.readers
      ?.filter((r) => r.is_registered)
      .map((r) => [r.reader_id, r.card_number + ' · ' + r.full_name]),
    book: d.books?.map((b) => [b.book_id, b.book_cipher + ' · ' + b.title]),
    author: d.authors?.map((a) => [a.author_id, a.full_name]),
    education: Object.entries(education).slice(0, 3),
    event_type: Object.entries(types),
  }
})
watch(
  () => form.value.reader,
  (n) => {
    if (mode.value === 'loans') form.value.hall = current(reader(n))
  },
)
const available = ref(null)
watch(
  () => [
    form.value.book,
    form.value.hall,
    form.value.from_hall,
    form.value.event_type,
  ],
  async ([b, h, from, event], old, cleanup) => {
    available.value = null
    const target =
      mode.value === 'loans'
        ? h
        : mode.value === 'movements' && event !== 'receive'
          ? from
          : null
    if (!target || !b) return
    let valid = true
    cleanup(() => (valid = false))
    const result = await api.get('books/' + b + '/stock/')
    if (valid)
      available.value = result.find((x) => x.hall_id === target)?.available ?? 0
  },
)
const invalid = computed(() =>
  mode.value === 'loans'
    ? !(available.value > 0)
    : mode.value === 'movements' &&
      form.value.event_type !== 'receive' &&
      (available.value < form.value.quantity ||
        (form.value.event_type === 'transfer' &&
          form.value.from_hall === form.value.to_hall)),
)
async function change(request, message = 'Сохранено', reopen = false) {
  if (saving.value) return
  saving.value = true
  error.value = ''
  try {
    const result = await request()
    modal.value.close()
    session.message = message
    await load()
    if (reopen && find(key, selected.value[id]))
      await open(find(key, selected.value[id]))
    return result
  } catch (e) {
    error.value = e.message
  } finally {
    saving.value = false
  }
}
function save() {
  const payload = Object.fromEntries(
    fields.value.map((f) => [f, form.value[f]]),
  )
  if (mode.value === 'link')
    return change(
      () =>
        api.post('book-authors/', { ...payload, book: selected.value.book_id }),
      'Автор добавлен',
      true,
    )
  if (mode.value !== key)
    return change(() => api.post(path.value + mode.value + '/', payload))
  if (selected.value) return change(() => api.patch(path.value, payload))
  return change(() => api.post(key + '/', payload))
}
function remove() {
  if (confirm(key === 'readers' ? 'Выписать читателя?' : 'Удалить запись?'))
    change(() => api.delete(path.value), 'Готово')
}
function closeLoan(reason) {
  if (
    confirm(
      reason === 'lost'
        ? 'Закрыть выдачу и списать экземпляр?'
        : 'Оформить возврат?',
    )
  )
    change(() => api.post(path.value + 'close/', { reason }), 'Выдача закрыта')
}
async function exclude() {
  if (!confirm('Исключить всех, кто не подтверждал регистрацию более года?'))
    return
  const result = await change(() => api.post('readers/exclude-expired/'))
  if (result)
    alert(
      'Исключено · ' +
        result.excluded.length +
        '\n' +
        result.excluded.map((n) => reader(n)?.full_name || n).join('\n'),
    )
}
</script>
<template>
  <header>
    <h1>{{ title }}</h1>
    <v-btn v-if="staff" :disabled="!data[key]" @click="edit(key)"
      ><Plus />{{ add }}</v-btn
    >
  </header>
  <div class="tools">
    <label class="search"
      ><Search /><input placeholder="Поиск по таблице" v-model="search"
    /></label>
    <select v-if="key === 'loans'" v-model="status">
      <option value="">Все выдачи</option>
      <option value="open">Открытые</option>
      <option value="late">Просроченные</option>
      <option value="closed">Закрытые</option>
    </select>
    <template v-if="key === 'readers'"
      ><select v-model="hall">
        <option value="">Все залы</option>
        <option v-for="h in data.halls" :value="h.hall_id">
          {{ h.hall_name }}
        </option>
      </select>
      <select v-model="status">
        <option value="">Все читатели</option>
        <option value="active">Записаны</option>
        <option value="inactive">Выписаны</option>
      </select>
      <button class="danger" @click="exclude">
        Исключить без перерегистрации
      </button></template
    >
  </div>
  <p class="error" v-if="error && !modal?.open">
    {{ error }} <button @click="load">Обновить</button>
  </p>
  <div class="panel">
    <table>
      <thead>
        <tr>
          <th v-for="c in columns[key]">{{ c }}</th>
          <th />
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="r in filtered.slice((page - 1) * 10, page * 10)"
          :key="r[id]"
          tabindex="0"
          @keydown.enter="open(r)"
          @click="open(r)"
        >
          <td v-for="(v, i) in cells(r)">
            <span
              :class="{
                badge: key === 'loans' && i === 5,
                late: v === 'Просрочена',
              }"
              >{{ v }}</span
            >
          </td>
          <td><ChevronRight /></td>
        </tr>
      </tbody>
    </table>
    <p v-if="!filtered.length">
      {{ session.busy ? 'Загрузка…' : 'Нет записей' }}
    </p>
  </div>
  <footer class="pager">
    Найдено · {{ filtered.length
    }}<button :disabled="page === 1" @click="page--">Назад</button>{{ page }} /
    {{ Math.ceil(filtered.length / 10) || 1
    }}<button :disabled="page * 10 >= filtered.length" @click="page++">
      Далее
    </button>
  </footer>
  <dialog ref="modal" @close="error = ''">
    <header>
      <h2>
        {{
          mode
            ? selected && mode === key
              ? 'Редактирование'
              : sections[mode][1]
            : title
        }}
      </h2>
      <button aria-label="Закрыть" @click="modal.close()"><X /></button>
    </header>
    <form v-if="mode" @submit.prevent="save">
      <input
        v-if="mode === 'loans'"
        v-model="lookup"
        placeholder="Поиск по билету или ФИО"
      />
      <input
        v-if="['loans', 'movements'].includes(mode)"
        v-model="bookQuery"
        placeholder="Поиск по шифру или названию"
      />
      <label v-for="f in fields" :key="f"
        >{{ names[f] }}
        <select
          v-if="options[f]"
          v-model="form[f]"
          required
          :disabled="f === 'hall'"
        >
          <option disabled :value="undefined">Выберите значение</option>
          <option v-for="[v, t] in choices(f)" :value="v">{{ t }}</option>
        </select>
        <input
          v-else-if="f === 'has_degree'"
          type="checkbox"
          v-model="form[f]"
        />
        <input
          v-else
          required
          v-model="form[f]"
          :type="
            f === 'birth_date'
              ? 'date'
              : [
                    'quantity',
                    'publication_year',
                    'hall_number',
                    'capacity',
                    'author_order',
                  ].includes(f)
                ? 'number'
                : 'text'
          "
          min="1"
        />
      </label>
      <p v-if="available !== null">Свободно экземпляров · {{ available }}</p>
      <p v-if="invalid && mode === 'movements'">
        Проверьте количество и выбранные залы.
      </p>
      <v-btn type="submit" :disabled="invalid || saving">Сохранить</v-btn>
    </form>
    <template v-else-if="selected">
      <dl>
        <template v-for="(v, i) in cells(selected)"
          ><dt>{{ columns[key][i] }}</dt>
          <dd>{{ v }}</dd></template
        >
      </dl>
      <template v-if="key === 'books'"
        ><p>{{ selected.publisher }} · {{ selected.section }}</p>
        <table>
          <thead>
            <tr>
              <th>Зал</th>
              <th>Всего</th>
              <th>Свободно</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="h in details">
              <td>{{ h.hall_name }}</td>
              <td>{{ h.copies }}</td>
              <td>{{ h.available }}</td>
            </tr>
          </tbody>
        </table>
        <template v-if="staff"
          ><p v-for="a in selected.authors">
            {{ a.author_info.full_name }}
            <button
              @click="
                confirm('Убрать автора книги?') &&
                change(
                  () => api.delete('book-authors/' + a.id + '/'),
                  'Связь удалена',
                  true,
                )
              "
            >
              Убрать
            </button>
          </p>
          <button @click="edit('link')">+ Добавить автора</button></template
        ></template
      >
      <template v-if="key === 'halls'"
        ><h3>Читатели · {{ details.length }}</h3>
        <p v-for="r in details">{{ r.full_name }}</p>
        <h3>Фонд · свободно / всего</h3>
        <p v-for="b in stock">
          {{ b.title }} · {{ b.available }} / {{ b.copies }}
        </p></template
      >
      <template v-if="key === 'readers'"
        ><p>
          Паспорт · {{ selected.passport_number }}<br />Дата рождения ·
          {{ selected.birth_date }}<br />Телефон · {{ selected.phone
          }}<br />Подтверждение · {{ date(selected.last_confirmed_at) }}
        </p>
        <p>
          {{ selected.address }} · {{ education[selected.education] }} ·
          {{ selected.has_degree ? 'Есть степень' : 'Без степени' }}
        </p>
        <h3>История регистрации</h3>
        <p v-for="p in selected.periods">
          {{ room(p.hall) }} · {{ date(p.start_at) }} —
          {{ p.end_at ? date(p.end_at) : 'сейчас' }}
        </p>
        <h3>На руках · {{ details.length }}</h3>
        <p v-for="l in details">{{ book(l.book) }}</p>
        <div class="actions">
          <template v-if="selected.is_registered"
            ><button @click="edit('confirm')">Подтвердить регистрацию</button
            ><button @click="edit('transfer')">Перевести</button></template
          ><button v-else @click="edit('register')">Записать повторно</button>
        </div></template
      >
      <p v-if="key === 'movements'">{{ selected.writeoff_reason }}</p>
      <div class="actions" v-if="key === 'loans' && !selected.closed_at">
        <v-btn @click="closeLoan('returned')">Вернуть</v-btn
        ><button class="danger" @click="closeLoan('lost')">
          Оформить потерю
        </button>
      </div>
      <div
        class="actions"
        v-if="staff && !['loans', 'movements'].includes(key)"
      >
        <v-btn @click="edit(key, selected)">Изменить</v-btn
        ><button
          class="danger"
          v-if="key !== 'readers' || selected.is_registered"
          :disabled="key === 'readers' && !!details.length"
          @click="remove"
        >
          {{ key === 'readers' ? 'Выписать' : 'Удалить' }}
        </button>
      </div>
    </template>
    <p class="error" v-if="error">{{ error }}</p>
  </dialog>
</template>
