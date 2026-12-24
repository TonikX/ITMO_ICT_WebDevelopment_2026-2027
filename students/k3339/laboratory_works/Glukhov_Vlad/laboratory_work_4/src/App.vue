<script setup>
import { computed, ref, onMounted, watch } from 'vue'
import { api, collection, days, fmt, options, price } from './api'
import Reports from './Reports.vue'

const menu = [
  ['home', 'Обзор', 'view-dashboard-outline'],
  ['rooms', 'Номера', 'bed-king-outline'],
  ['guests', 'Постояльцы', 'account-multiple-outline'],
  ['stays', 'Проживание', 'key-outline'],
  ['employees', 'Сотрудники', 'badge-account-outline'],
  ['shifts', 'График уборки', 'calendar-month-outline'],
  ['reports', 'Запросы и отчёты', 'chart-box-outline'],
  ['account', 'Личный кабинет', 'account-circle-outline'],
]
const user = ref(null),
  page = ref('home'),
  db = ref({}),
  busy = ref(false),
  ready = ref(false)
const date = ref(''),
  free = ref([]),
  registering = ref(false),
  drawer = ref(false),
  auth = ref({})
const error = ref(''),
  toast = ref(''),
  dialog = ref(null),
  form = ref({}),
  formError = ref('')
const search = ref(''),
  filter = ref('Все')
const staff = computed(() => user.value?.is_staff)
const allowed = computed(() =>
  menu.filter(([id]) => staff.value || ['home', 'rooms', 'account'].includes(id)),
)
const title = computed(() => menu.find(([id]) => id === page.value)[1])
const fullName = computed(
  () =>
    [user.value?.first_name, user.value?.last_name].filter(Boolean).join(' ') ||
    user.value?.username,
)
const today = computed(() =>
  new Date(date.value).toLocaleDateString('ru-RU', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    timeZone: 'UTC',
  }),
)
const current = computed(() => db.value.stays.filter((s) => !s.check_out))
const weekday = computed(() => new Date(date.value).getUTCDay() || 7)
const cleaners = computed(() => db.value.shifts.filter((s) => s.weekday === weekday.value))
const available = (room) => free.value.includes(room.id)
const activeStay = (room) => current.value.find((s) => s.room === room.id)
const metrics = computed(() => {
  const total = db.value.rooms.length,
    occupied = total - free.value.length
  return [
    ['Номеров', total, 'bed-king-outline'],
    ['Свободно', free.value.length, 'door-open'],
    ['Занято', occupied, 'key-outline'],
    ['Загрузка', (total ? Math.round((100 * occupied) / total) : 0) + '%', 'chart-donut'],
  ]
})
function go(id) {
  page.value = id
  drawer.value = false
  search.value = ''
  filter.value = 'Все'
  window.scrollTo(0, 0)
}
function clearUser() {
  sessionStorage.removeItem('token')
  ready.value = false
  user.value = null
  db.value = {}
  auth.value = {}
  dialog.value = null
  toast.value = ''
  go('home')
}
window.addEventListener('session-end', clearUser)
async function load() {
  const profile = await api('/auth/users/me/')
  const names = ['rooms', 'floors']
  if (profile.is_staff) names.push('stays', 'employees', 'shifts', 'guests')
  const [inventory, ...rows] = await Promise.all([
    api('/api/availability/'),
    ...names.map(collection),
  ])
  db.value = {
    stays: [],
    employees: [],
    shifts: [],
    guests: [],
    ...Object.fromEntries(names.map((n, i) => [n, rows[i]])),
  }
  user.value = profile
  date.value = inventory.date
  free.value = inventory.rooms.map((r) => r.id)
  ready.value = true
}
async function run(fn) {
  if (busy.value) return
  busy.value = true
  error.value = ''
  formError.value = ''
  try {
    await fn()
  } catch (e) {
    if (dialog.value) formError.value = e.message
    else error.value = e.message
  } finally {
    busy.value = false
  }
}
function login() {
  run(async () => {
    const { username, password, email } = auth.value
    if (registering.value) {
      await api('/auth/users/', 'POST', { username, password, email })
      registering.value = false
    }
    sessionStorage.token = (
      await api('/auth/token/login/', 'POST', { username, password })
    ).auth_token
    auth.value = {}
    await load()
  })
}
function logout() {
  run(async () => {
    try {
      await api('/auth/token/logout/', 'POST')
    } finally {
      clearUser()
    }
  })
}
onMounted(() => {
  if (sessionStorage.token) run(load)
})
const names = [
  ['last_name', 'Фамилия'],
  ['first_name', 'Имя'],
  ['patronymic', 'Отчество', 'text', true],
]
const fieldSets = computed(() => {
  if (!ready.value) return {}
  const floors = db.value.floors.map((f) => f.number)
  const choices = (rows, key = 'full_name') => rows.map((r) => ({ value: r.id, title: r[key] }))
  return {
    floors: [['number', 'Этаж', 'number']],
    rooms: [
      ['number', 'Номер'],
      ['floor', 'Этаж', floors],
      ['kind', 'Тип номера', options(['Одноместный', 'Двухместный', 'Трёхместный'])],
      ['daily_rate', 'Тариф за сутки, ₽', 'number'],
      ['phone', 'Телефон'],
    ],
    guests: [...names, ['city', 'Город'], ['passport_number', 'Номер паспорта']],
    employees: names,
    stays: [
      [
        'guest',
        'Постоялец',
        choices(db.value.guests.filter((g) => !current.value.some((s) => s.guest === g.id))),
      ],
      ['room', 'Свободный номер', choices(db.value.rooms.filter(available), 'number')],
      ['check_in', 'Дата заезда', 'date'],
    ],
    checkout: [['check_out', 'Дата выезда', 'date']],
    shifts: [
      ['employee', 'Сотрудник', choices(db.value.employees.filter((e) => e.active))],
      ['weekday', 'День недели', options(days)],
      ['floor', 'Этаж', floors],
    ],
    account: [
      ['first_name', 'Имя', 'text', true],
      ['last_name', 'Фамилия', 'text', true],
      ['email', 'Электронная почта', 'email', true],
    ],
  }
})
const add = {
  floors: 'Добавить этаж',
  rooms: 'Добавить номер',
  guests: 'Добавить гостя',
  employees: 'Принять на работу',
  shifts: 'Назначить смену',
  stays: 'Заселить',
  checkout: 'Оформить выезд',
}
const edit = {
  rooms: 'Изменить номер',
  guests: 'Изменить карточку',
  employees: 'Изменить сотрудника',
  shifts: 'Изменить смену',
  account: 'Изменить профиль',
}
function open(key, row = {}, mode = 'save') {
  formError.value = ''
  const fields = fieldSets.value[key]
  const label =
    mode === 'delete'
      ? key === 'employees'
        ? 'Уволить сотрудника'
        : 'Удалить запись'
      : (row.id && edit[key]) || add[key]
  dialog.value = {
    key,
    id: row.id,
    label,
    mode,
    fields,
    subject: row.full_name || row.guest_name || row.employee_name || row.number,
  }
  form.value = Object.fromEntries(
    fields.map(([k, , type]) => [k, row[k] ?? (type === 'date' ? date.value : null)]),
  )
}
function save() {
  run(async () => {
    const { key, id, mode, fields } = dialog.value
    const remove = mode === 'delete'
    if (
      !remove &&
      fields.some(([k, , , optional]) => !optional && !String(form.value[k] ?? '').trim())
    )
      throw Error('Заполните обязательные поля.')
    for (const [k, , , optional] of fields) if (optional && !form.value[k]) form.value[k] = ''
    const url =
      key === 'account'
        ? '/auth/users/me/'
        : key === 'checkout'
          ? '/api/stays/' + id + '/checkout/'
          : '/api/' + key + '/' + (id ? id + '/' : '')
    await api(
      url,
      remove ? 'DELETE' : id && key !== 'checkout' ? 'PATCH' : 'POST',
      remove ? undefined : form.value,
    )
    dialog.value = null
    toast.value = remove ? 'Действие выполнено' : 'Изменения сохранены'
    await load()
  })
}
const columns = {
  rooms: ['Номер', 'Этаж', 'Тип', 'Тариф в сутки', 'Телефон', 'Статус'],
  guests: ['Постоялец', 'Город', 'Паспорт', 'Номер'],
  stays: ['Постоялец', 'Номер', 'Заезд', 'Выезд', 'Тариф в сутки'],
  employees: ['Сотрудник', 'Статус', 'Смен в неделю'],
}
const filters = {
  rooms: ['Все', 'Свободно', 'Занято'],
  stays: ['Все', 'Проживают', 'Выехали'],
  employees: ['Все', 'В штате', 'Уволены'],
}
const rows = computed(() => {
  const key = page.value
  return (db.value[key] || []).filter((r) => {
    const f = filters[key]
    const state = key === 'rooms' ? available(r) : key === 'stays' ? !r.check_out : r.active
    return (
      (!f || filter.value === 'Все' || filter.value === f[state ? 1 : 2]) &&
      Object.values(r)
        .join(' ')
        .toLowerCase()
        .includes((search.value || '').trim().toLowerCase())
    )
  })
})
watch(registering, () => {
  error.value = ''
})
</script>

<template>
  <v-app>
    <v-progress-linear v-if="busy" color="primary" indeterminate fixed style="z-index: 3000" />
    <div v-if="!ready" class="login">
      <aside class="welcome">
        <div class="brand">
          <i aria-hidden="true" class="mdi mdi-office-building-outline" />Линия
        </div>
        <div class="portal"><i aria-hidden="true" class="mdi mdi-key-variant" /></div>
        <div class="welcome-caption">Служба приёма и размещения</div>
      </aside>
      <form class="auth" @submit.prevent="login">
        <div class="eyebrow">Гостиница «Линия»</div>
        <h1>{{ registering ? 'Регистрация' : 'Вход в систему' }}</h1>
        <v-text-field label="Логин" autocomplete="username" required v-model.trim="auth.username" />
        <v-text-field
          v-if="registering"
          label="Электронная почта"
          type="email"
          required
          v-model.trim="auth.email"
        />
        <v-text-field
          label="Пароль"
          type="password"
          :autocomplete="registering ? 'new-password' : 'current-password'"
          required
          v-model="auth.password"
        />
        <small v-if="registering"
          >От 8 символов. Новым пользователям доступны номера и личный кабинет.</small
        >
        <p class="err" role="alert" v-if="error">{{ error }}</p>
        <v-btn type="submit" color="primary" height="48" :loading="busy">{{
          registering ? 'Создать аккаунт' : 'Войти'
        }}</v-btn>
        <v-btn variant="text" color="primary" @click="registering = !registering">{{
          registering ? 'Уже есть аккаунт' : 'Зарегистрироваться'
        }}</v-btn>
      </form>
    </div>
    <div v-else class="shell">
      <button class="curtain" v-if="drawer" @click="drawer = false" aria-label="Закрыть меню" />
      <nav :class="{ shown: drawer }">
        <div class="brand">
          <i aria-hidden="true" class="mdi mdi-office-building-outline" />Линия
        </div>
        <template v-for="[id, name, icon] in allowed" :key="id">
          <small v-if="id === 'home'">Гостиница</small
          ><small v-if="id === 'employees'">Управление</small>
          <div class="spacer" v-if="id === 'account'" />
          <button :class="{ chosen: page === id }" @click="go(id)">
            <i aria-hidden="true" :class="'mdi mdi-' + icon" />{{ name }}
          </button>
        </template>
        <button @click="logout"><i aria-hidden="true" class="mdi mdi-logout" />Выйти</button>
      </nav>
      <main>
        <header>
          <button aria-label="Меню" class="mobile icon" @click="drawer = true">
            <i aria-hidden="true" class="mdi mdi-menu" />
          </button>
          <span class="date"
            ><i aria-hidden="true" class="mdi mdi-calendar-blank-outline" />{{ today }}</span
          >
          <button
            class="icon"
            title="Обновить данные"
            aria-label="Обновить данные"
            @click="run(load)"
          >
            <i aria-hidden="true" class="mdi mdi-refresh" />
          </button>
          <button class="who" @click="go('account')">
            <span class="avatar">{{ fullName[0].toUpperCase() }}</span
            ><span
              >{{ fullName }}<small>{{ staff ? 'Администратор' : 'Пользователь' }}</small></span
            >
          </button>
        </header>
        <article>
          <div class="head">
            <h1>{{ page === 'home' ? 'Обзор гостиницы' : title }}</h1>
            <div class="actions" v-if="staff">
              <v-btn v-if="page === 'rooms'" color="secondary" @click="open('floors')"
                >Добавить этаж</v-btn
              >
              <v-btn
                v-if="add[page] || page === 'home'"
                color="primary"
                prepend-icon="mdi-plus"
                @click="open(page === 'home' ? 'stays' : page)"
                >{{ page === 'home' ? 'Заселить гостя' : add[page] }}</v-btn
              >
            </div>
          </div>
          <v-alert type="error" variant="tonal" v-if="error" closable @click:close="error = ''">{{
            error
          }}</v-alert>
          <template v-if="page === 'home'">
            <div class="metrics">
              <div class="panel metric" v-for="[label, value, icon] in metrics" :key="label">
                <div>
                  <small>{{ label }}</small
                  ><strong>{{ value }}</strong>
                </div>
                <i aria-hidden="true" :class="'mdi mdi-' + icon" />
              </div>
            </div>
            <section class="panel pad inventory">
              <div class="bar">
                <h2>Номерной фонд</h2>
                <div class="legend"><span>Свободно</span><span>Занято</span></div>
              </div>
              <p v-if="!db.floors.length">Этажей пока нет. Добавьте этаж в разделе «Номера».</p>
              <div class="level" v-for="f in db.floors" :key="f.id">
                <b>{{ f.number }} этаж</b>
                <div class="tiles">
                  <button
                    v-for="r in db.rooms.filter((x) => x.floor === f.number)"
                    :key="r.id"
                    class="tile"
                    :class="{ taken: !available(r) }"
                    @click="
                      !staff
                        ? go('rooms')
                        : available(r)
                          ? open('stays', { room: r.id })
                          : open('checkout', activeStay(r))
                    "
                  >
                    <div>
                      <strong>{{ r.number }}</strong
                      ><i
                        aria-hidden="true"
                        class="mdi"
                        :class="available(r) ? 'mdi-door-open' : 'mdi-key-outline'"
                      />
                    </div>
                    <small>{{ activeStay(r)?.guest_name || r.kind_label }}</small>
                  </button>
                </div>
              </div>
            </section>
            <div v-if="staff" class="pair">
              <section class="panel pad">
                <div class="bar">
                  <h2>Последние заезды</h2>
                  <button @click="go('stays')">Все заезды ↗</button>
                </div>
                <div class="entry" v-for="s in db.stays.slice(0, 4)" :key="s.id">
                  <b>№ {{ s.room_number }}</b
                  ><span>{{ s.guest_name }}</span
                  ><small>{{ fmt(s.check_in) }}</small>
                </div>
                <small v-if="!db.stays.length">Заездов пока нет</small>
              </section>
              <section class="panel pad">
                <div class="bar">
                  <h2>Уборка сегодня</h2>
                  <button @click="go('shifts')">График ↗</button>
                </div>
                <div class="entry" v-for="s in cleaners" :key="s.id">
                  <b>{{ s.floor }} этаж</b>{{ s.employee_name }}
                </div>
                <small v-if="!cleaners.length">Смен на сегодня нет</small>
              </section>
            </div>
          </template>
          <section class="panel" v-else-if="columns[page]">
            <div class="toolbar">
              <v-text-field
                v-model="search"
                density="compact"
                prepend-inner-icon="mdi-magnify"
                :placeholder="page === 'guests' ? 'Имя, город или паспорт' : 'Поиск'"
                aria-label="Поиск"
                clearable
                @click:clear="search = ''"
              />
              <div class="tabs">
                <button
                  v-for="f in filters[page]"
                  :key="f"
                  :class="{ selected: f === filter }"
                  @click="filter = f"
                >
                  {{ f }}
                </button>
              </div>
            </div>
            <div class="scroll">
              <table>
                <thead>
                  <tr>
                    <th v-for="c in columns[page]" :key="c">{{ c }}</th>
                    <th v-if="staff">Действия</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="r in rows" :key="r.id">
                    <template v-if="page === 'rooms'"
                      ><td>№ {{ r.number }}</td>
                      <td>{{ r.floor }}</td>
                      <td>{{ r.kind_label }}</td>
                      <td>{{ price(r.daily_rate) }}</td>
                      <td>{{ r.phone }}</td>
                      <td>
                        <span class="tag" :class="{ taken: !available(r) }">{{
                          available(r) ? 'Свободно' : 'Занято'
                        }}</span>
                      </td></template
                    >
                    <template v-if="page === 'guests'"
                      ><td>{{ r.full_name }}</td>
                      <td>{{ r.city }}</td>
                      <td>{{ r.passport_number }}</td>
                      <td>
                        {{ current.find((s) => s.guest === r.id)?.room_number || '—' }}
                      </td></template
                    >
                    <template v-if="page === 'stays'"
                      ><td>{{ r.guest_name }}</td>
                      <td>№ {{ r.room_number }}</td>
                      <td>{{ fmt(r.check_in) }}</td>
                      <td>{{ r.check_out ? fmt(r.check_out) : 'Проживает' }}</td>
                      <td>{{ price(r.daily_rate) }}</td></template
                    >
                    <template v-if="page === 'employees'"
                      ><td>{{ r.full_name }}</td>
                      <td>{{ r.active ? 'В штате' : 'Уволен' }}</td>
                      <td>{{ db.shifts.filter((s) => s.employee === r.id).length }}</td></template
                    >
                    <td v-if="staff">
                      <template v-if="page === 'stays'"
                        ><button class="link" v-if="!r.check_out" @click="open('checkout', r)">
                          Выселить</button
                        ><span v-else>—</span></template
                      >
                      <template v-else-if="r.active !== false">
                        <button class="icon" aria-label="Изменить" @click="open(page, r)">
                          <i aria-hidden="true" class="mdi mdi-pencil-outline" />
                        </button>
                        <button
                          :class="page === 'employees' ? 'link' : 'icon'"
                          @click="open(page, r, 'delete')"
                          :aria-label="page === 'employees' ? 'Уволить' : 'Удалить'"
                        >
                          <template v-if="page === 'employees'">Уволить</template
                          ><i v-else class="mdi mdi-trash-can-outline" />
                        </button>
                      </template>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            <div v-if="!rows.length" class="pad">Записей нет</div>
          </section>
          <section v-else-if="page === 'shifts'" class="panel scroll">
            <table class="week">
              <thead>
                <tr>
                  <th>Этаж</th>
                  <th v-for="(d, i) in days" :key="d" :class="{ today: weekday === i + 1 }">
                    {{ d.slice(0, 2) }}
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="f in db.floors" :key="f.id">
                  <td>{{ f.number }}</td>
                  <td v-for="n in 7" :key="n" :class="{ today: n === weekday }">
                    <button
                      v-for="s in db.shifts.filter((x) => x.weekday === n && x.floor === f.number)"
                      :key="s.id"
                      @click="open('shifts', s)"
                      :title="s.employee_name"
                    >
                      {{ s.employee_name.split(' ')[0] }} {{ s.employee_name.split(' ')[1]?.[0] }}.
                    </button>
                    <button
                      @click="open('shifts', { floor: f.number, weekday: n })"
                      aria-label="Добавить смену"
                    >
                      +
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </section>
          <Reports v-else-if="page === 'reports'" :db="db" :date="date" />
          <section class="panel pad profile" v-else>
            <h2>{{ fullName }}</h2>
            <p>Логин · {{ user.username }}</p>
            <p>Электронная почта · {{ user.email || 'не указана' }}</p>
            <v-btn color="primary" @click="open('account', user)">Изменить профиль</v-btn>
          </section>
        </article>
      </main>
    </div>
    <v-dialog
      transition="fade-transition"
      :model-value="!!dialog"
      :persistent="busy"
      max-width="480"
      @update:model-value="dialog = null"
    >
      <form class="panel pad form" v-if="dialog" @submit.prevent="save">
        <div class="bar">
          <h2>{{ dialog.label }}</h2>
          <button
            type="button"
            aria-label="Закрыть"
            class="icon"
            @click="dialog = null"
            :disabled="busy"
          >
            <i aria-hidden="true" class="mdi mdi-close" />
          </button>
        </div>
        <p v-if="dialog.mode === 'delete'">
          Подтвердите действие для записи «{{ dialog.subject }}».
        </p>
        <template v-else>
          <p v-if="dialog.key === 'checkout'">
            {{ dialog.subject }} · № {{ db.stays.find((s) => s.id === dialog.id)?.room_number
            }}<small>Выезд возможен со следующего дня после заезда.</small>
          </p>
          <template v-for="[key, label, type, optional] in dialog.fields" :key="key">
            <v-autocomplete
              v-if="Array.isArray(type)"
              :items="type"
              :label="label"
              v-model="form[key]"
              no-data-text="Нет доступных вариантов"
            />
            <v-text-field
              v-else
              v-model="form[key]"
              :type="type || 'text'"
              :required="!optional"
              :label="label"
              :step="key === 'daily_rate' ? 0.01 : undefined"
              :max="type === 'date' ? date : undefined"
            />
          </template>
          <small v-if="dialog.key === 'stays'"
            >Нового гостя сначала добавьте в разделе «Постояльцы».</small
          >
        </template>
        <p class="err" role="alert" v-if="formError">{{ formError }}</p>
        <div class="actions">
          <v-btn
            v-if="dialog.key === 'shifts' && dialog.id && dialog.mode !== 'delete'"
            color="error"
            variant="text"
            @click="
              open(
                'shifts',
                db.shifts.find((s) => s.id === dialog.id),
                'delete',
              )
            "
            >Удалить</v-btn
          >
          <v-btn variant="text" :disabled="busy" @click="dialog = null">Отмена</v-btn>
          <v-btn
            type="submit"
            :loading="busy"
            :color="dialog.mode === 'delete' ? 'error' : 'primary'"
            >{{ dialog.mode === 'delete' ? 'Подтвердить' : 'Сохранить' }}</v-btn
          >
        </div>
      </form>
    </v-dialog>
    <v-snackbar :model-value="!!toast" @update:model-value="toast = ''" :timeout="2200">{{
      toast
    }}</v-snackbar>
  </v-app>
</template>
