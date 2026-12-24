<template>
  <div>
    <div class="d-flex align-center mb-4">
      <h1>Самолёты</h1>
      <v-spacer />
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreate">Добавить</v-btn>
    </div>

    <v-table>
      <thead>
        <tr>
          <th>Борт</th>
          <th>Тип</th>
          <th>Компания</th>
          <th>Мест</th>
          <th>Скорость</th>
          <th>Статус</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="a in aircrafts" :key="a.id">
          <td>{{ a.register_number }}</td>
          <td>{{ typeName(a.aircraft_type) }}</td>
          <td>{{ companyName(a.company) }}</td>
          <td>{{ a.seats }}</td>
          <td>{{ a.speed }}</td>
          <td>
            <v-chip :color="a.status === 'operational' ? 'green' : 'orange'" size="small">
              {{ a.status === 'operational' ? 'Готов к вылету' : 'В ремонте' }}
            </v-chip>
          </td>
          <td class="text-right">
            <v-btn icon="mdi-pencil" size="small" variant="text" @click="openEdit(a)" />
            <v-btn icon="mdi-delete" size="small" variant="text" color="red" @click="remove(a)" />
          </td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="dialog" max-width="600">
      <v-card>
        <v-card-title>{{ editing ? 'Редактировать самолёт' : 'Новый самолёт' }}</v-card-title>
        <v-card-text>
          <v-text-field label="Бортовой номер" v-model="form.register_number" />
          <v-select
            label="Тип самолёта"
            v-model="form.aircraft_type"
            :items="types"
            item-title="model"
            item-value="id"
          />
          <v-select
            label="Компания"
            v-model="form.company"
            :items="companies"
            item-title="name"
            item-value="id"
          />
          <v-text-field label="Мест" type="number" v-model.number="form.seats" />
          <v-text-field label="Скорость" type="number" v-model.number="form.speed" />
          <v-select
            label="Статус"
            v-model="form.status"
            :items="[
              { title: 'Готов к вылету', value: 'operational' },
              { title: 'В ремонте', value: 'repair' },
            ]"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" @click="save">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import http from '@/api/http'

const aircrafts = ref([])
const types = ref([])
const companies = ref([])

const dialog = ref(false)
const editing = ref(null)
const form = ref({})

function emptyForm() {
  return {
    register_number: '',
    aircraft_type: null,
    company: null,
    seats: 0,
    speed: 0,
    status: 'operational',
  }
}

function typeName(id) {
  return types.value.find((t) => t.id === id)?.model || id
}
function companyName(id) {
  return companies.value.find((c) => c.id === id)?.name || id
}

async function load() {
  const [a, t, c] = await Promise.all([
    http.get('/api/airport/aircrafts/'),
    http.get('/api/airport/aircraft-types/'),
    http.get('/api/airport/companies/'),
  ])
  aircrafts.value = a.data
  types.value = t.data
  companies.value = c.data
}

function openCreate() {
  editing.value = null
  form.value = emptyForm()
  dialog.value = true
}

function openEdit(a) {
  editing.value = a
  form.value = { ...a }
  dialog.value = true
}

async function save() {
  try {
    if (editing.value) {
      await http.put(`/api/airport/aircrafts/${editing.value.id}/`, form.value)
    } else {
      await http.post('/api/airport/aircrafts/', form.value)
    }
    dialog.value = false
    await load()
  } catch (e) {
    alert('Ошибка: ' + JSON.stringify(e.response?.data || e.message))
  }
}

async function remove(a) {
  if (!confirm(`Удалить самолёт ${a.register_number}?`)) return
  try {
    await http.delete(`/api/airport/aircrafts/${a.id}/`)
    await load()
  } catch (e) {
    alert('Ошибка: ' + JSON.stringify(e.response?.data || e.message))
  }
}

onMounted(load)
</script>