<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { mdiPlus, mdiPencilOutline, mdiTrashCanOutline, mdiMagnify } from '@mdi/js'
import { api, read, user, errorText, message } from '../api.js'
import { selectedFields } from '../format.js'
import AscentList from '../components/AscentList.vue'
import Modal from '../components/Modal.vue'

const directories = {
  clubs: {
    title: 'Клубы', add: 'Добавить клуб', details: 'Состав клуба',
    fields: ['name', 'country', 'city', 'contact_person', 'phone', 'email']
  },
  climbers: {
    title: 'Альпинисты', add: 'Добавить альпиниста', details: 'История выходов',
    fields: ['full_name', 'club', 'address', 'phone', 'user']
  },
  sections: {
    title: 'Отделения', add: 'Добавить отделение', details: 'История выходов',
    fields: ['name', 'club']
  },
  mountains: {
    title: 'Вершины', add: 'Добавить вершину', details: 'История выходов',
    fields: ['name', 'height_m', 'country', 'region']
  }
}
const labels = {
  name: 'Название', height_m: 'Высота, м', country: 'Страна', region: 'Район',
  city: 'Город', contact_person: 'Контактное лицо', phone: 'Телефон', email: 'Почта',
  full_name: 'ФИО', address: 'Адрес', user: 'Аккаунт', club: 'Клуб'
}
const type = useRoute().path.slice(1)
const config = directories[type]
const rows = ref([])
const clubs = ref([])
const accounts = ref([])
const error = ref('')
const modalError = ref('')
const busy = ref(false)
const loading = ref(false)
const search = ref('')
const current = ref(null)
const action = ref('')
const form = ref({})
const history = ref(null)
const selected = ref(null)
const detailsError = ref('')
const filtered = computed(() => {
  const needle = (search.value || '').trim().toLocaleLowerCase('ru')
  return rows.value.filter(r => Object.values(r).join(' ').toLocaleLowerCase('ru').includes(needle))
})

async function load() {
  error.value = ''
  loading.value = true
  try {
    rows.value = await read(type + '/')
    if (config.fields.includes('club')) clubs.value = await read('clubs/')
    if (type === 'climbers') accounts.value = await read('accounts/')
  } catch (e) {
    error.value = errorText(e)
  } finally {
    loading.value = false
  }
}
onMounted(load)

function open(name, row = {}) {
  current.value = row
  form.value = selectedFields(row, config.fields)
  action.value = name
  modalError.value = ''
}

async function submit() {
  const path = type + '/'
  const id = current.value.id
  busy.value = true
  try {
    if (action.value === 'delete') {
      await api.delete(path + id + '/')
    } else if (id) {
      await api.patch(path + id + '/', form.value)
    } else {
      await api.post(path, form.value)
      search.value = ''
    }
    message.value = action.value === 'delete' ? 'Запись удалена' : 'Изменения сохранены'
    action.value = ''
    selected.value = null
    await load()
  } catch (e) {
    modalError.value = errorText(e)
  } finally {
    busy.value = false
  }
}

async function details(row) {
  selected.value = row
  history.value = null
  detailsError.value = ''
  try {
    if (type === 'clubs') {
      const [people, sections] = await Promise.all([
        read('climbers/', { club: row.id }), read('sections/', { club: row.id })
      ])
      history.value = { people, sections }
    } else if (type === 'mountains') {
      history.value = (await read('mountains/' + row.id + '/')).ascents
    } else {
      const field = type === 'climbers' ? 'climber' : 'section'
      history.value = await read('ascents/', { [field]: row.id })
    }
  } catch (e) {
    detailsError.value = errorText(e)
  }
}
</script>

<template>
  <div class="stack">
    <div class="toolbar">
      <h1>{{ config.title }}</h1>
      <v-btn v-if="user?.is_staff" :prepend-icon="mdiPlus" color="primary" @click="open('edit')">{{ config.add }}</v-btn>
    </div>
    <v-text-field v-model="search" :prepend-inner-icon="mdiMagnify" clearable name="search" label="Поиск" @click:clear="search = ''"/>
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <v-progress-linear v-else-if="loading" indeterminate color="primary"/>
    <p v-else-if="!filtered.length" class="empty">Записей нет</p>
    <div v-else class="directory" :class="type">
      <article v-for="row in filtered" :key="row.id" class="item">
        <h2>{{ row.name || row.full_name }}</h2>
        <template v-if="type === 'mountains'">
          <p class="altitude">{{ row.height_m }} м</p>
          <p>{{ row.country }}, {{ row.region }}</p>
        </template>
        <template v-else-if="type === 'clubs'">
          <p>{{ row.country }}, {{ row.city }}</p>
          <p>{{ row.contact_person }}</p>
          <p>{{ row.phone }}<br>{{ row.email }}</p>
        </template>
        <template v-else>
          <p>{{ row.club_name }}</p>
          <template v-if="type === 'climbers'">
            <p>{{ row.address }}<br>{{ row.phone }}</p>
            <p class="muted">{{ row.username ? '@' + row.username : 'Без аккаунта' }}</p>
          </template>
        </template>
        <div class="row-actions">
          <button class="back" type="button" @click="details(row)">{{ config.details }}</button>
          <div v-if="user?.is_staff" class="tools">
            <v-btn :icon="mdiPencilOutline" size="small" variant="text" aria-label="Изменить" @click="open('edit', row)"/>
            <v-btn :icon="mdiTrashCanOutline" size="small" variant="text" aria-label="Удалить" @click="open('delete', row)"/>
          </div>
        </div>
      </article>
    </div>
    <Modal v-if="action" :title="action === 'delete' ? 'Удалить запись?' : current.id ? 'Изменить запись' : config.add"
      :busy="busy" :error="modalError" :danger="action === 'delete'" :submit="action === 'delete' ? 'Удалить' : 'Сохранить'"
      @close="action = ''" @save="submit">
      <p v-if="action === 'delete'">{{ current.name || current.full_name }}. Удаление невозможно при наличии связанных записей.</p>
      <template v-else>
        <template v-for="key in config.fields" :key="key">
          <v-autocomplete v-if="key === 'club'" v-model="form.club" :items="clubs" item-title="name" item-value="id" label="Клуб"/>
          <v-autocomplete v-else-if="key === 'user'" v-model="form.user" :items="accounts" clearable
            item-title="username" item-value="id" label="Аккаунт, если есть"/>
          <v-text-field v-else-if="key === 'height_m'" v-model.number="form.height_m" :label="labels[key]" type="number" min="1" required/>
          <v-text-field v-else v-model="form[key]" :name="key" :type="key === 'email' ? 'email' : key === 'phone' ? 'tel' : 'text'" :label="labels[key]" required/>
        </template>
      </template>
    </Modal>
    <v-dialog :model-value="Boolean(selected)" max-width="1050" @update:model-value="selected = null">
      <div v-if="selected" class="modal stack">
        <div class="toolbar">
          <h2>{{ selected.name || selected.full_name }}</h2>
          <v-btn variant="text" @click="selected = null">Закрыть</v-btn>
        </div>
        <v-alert v-if="detailsError" type="error">{{ detailsError }}</v-alert>
        <v-progress-linear v-else-if="!history" indeterminate/>
        <div v-else-if="type === 'clubs'" class="pair">
          <div><h3>Отделения ({{ history.sections.length }})</h3>
            <p class="line" v-for="s in history.sections" :key="s.id">{{ s.name }}</p></div>
          <div><h3>Альпинисты ({{ history.people.length }})</h3>
            <p class="line" v-for="p in history.people" :key="p.id">{{ p.full_name }}</p></div>
        </div>
        <AscentList v-else history :rows="history" :own="type === 'climbers' ? selected.id : undefined"/>
      </div>
    </v-dialog>
  </div>
</template>
