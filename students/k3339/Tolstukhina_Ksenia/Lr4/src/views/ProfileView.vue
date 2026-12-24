<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h2>Профиль</h2>
      <v-spacer />
      <v-btn v-if="auth.user" color="#4F10AD" prepend-icon="mdi-pencil" @click="openEdit">Редактировать</v-btn>
    </div>

    <v-card v-if="auth.user" class="pa-6" max-width="700">
      <v-table density="comfortable">
        <tbody>
          <tr><td class="text-medium-emphasis" style="width: 160px">Логин</td><td>{{ auth.user.username }}</td></tr>
          <tr><td class="text-medium-emphasis">Email</td><td>{{ auth.user.email }}</td></tr>
          <tr><td class="text-medium-emphasis">ФИО</td><td>{{ auth.user.full_name || '—' }}</td></tr>
          <tr><td class="text-medium-emphasis">Роль</td><td>{{ roleLabel(auth.user.role) }}</td></tr>
          <tr><td class="text-medium-emphasis">Клуб</td><td>{{ clubName(auth.user.club) }}</td></tr>
          <tr><td class="text-medium-emphasis">Телефон</td><td>{{ auth.user.phone || '—' }}</td></tr>
          <tr><td class="text-medium-emphasis">Адрес</td><td>{{ auth.user.address || '—' }}</td></tr>
        </tbody>
      </v-table>
    </v-card>
    <v-alert v-else type="info">Загрузка...</v-alert>

    <v-dialog v-model="dialog" max-width="560">
      <v-card class="pa-6">
        <h3 class="mb-4">Редактирование профиля</h3>

        <v-text-field v-model="form.email" label="Email" type="email" />
        <v-text-field v-model="form.full_name" label="ФИО" />
        <v-select
          v-model="form.club"
          :items="clubs"
          item-title="name"
          item-value="id"
          label="Клуб"
          clearable
        />
        <v-text-field v-model="form.phone" label="Телефон" />
        <v-text-field v-model="form.address" label="Адрес" />

        <v-alert v-if="err" type="error" class="mb-3">{{ err }}</v-alert>

        <v-card-actions>
          <v-spacer />
          <v-btn @click="dialog = false">Отмена</v-btn>
          <v-btn color="#4F10AD" @click="save" :loading="loading">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { auth } from '@/stores/auth'
import { http } from '@/api/http'
import { RESOURCES } from '@/config'

const dialog = ref(false)
const loading = ref(false)
const err = ref('')
const clubs = ref([])

const form = reactive({
  email: '',
  full_name: '',
  club: null,
  phone: '',
  address: '',
})

function roleLabel(role) {
  return { alpinist: 'Альпинист', employee: 'Сотрудник' }[role] || role || '—'
}

function clubName(id) {
  if (!id) return '—'
  return clubs.value.find((c) => c.id === id)?.name || `#${id}`
}

function openEdit() {
  err.value = ''
  form.email = auth.user.email || ''
  form.full_name = auth.user.full_name || ''
  form.club = auth.user.club || null
  form.phone = auth.user.phone || ''
  form.address = auth.user.address || ''
  dialog.value = true
}

async function save() {
  err.value = ''
  loading.value = true
  try {
    await auth.updateMe({
      email: form.email,
      full_name: form.full_name,
      club: form.club,
      phone: form.phone || null,
      address: form.address || null,
    })
    dialog.value = false
  } catch (e) {
    const d = e.response?.data
    err.value = d
      ? Object.entries(d).map(([k, v]) => `${k}: ${v}`).join('; ')
      : e.message
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  if (!auth.user) await auth.fetchMe().catch(() => {})
  try {
    const { data } = await http.get(RESOURCES.clubs)
    clubs.value = data.results || data
  } catch (_) {  }
})
</script>