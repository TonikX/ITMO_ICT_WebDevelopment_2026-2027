<template>
  <section class="admin-users-page">
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-6">
      <div>
        <div class="text-overline text-primary font-weight-bold">АДМИНИСТРИРОВАНИЕ</div>
        <h1 class="text-h4 font-weight-bold">Управление пользователями</h1>
        <p class="text-body-2 text-medium-emphasis mt-1">Создание учётных записей и управление ролями Staff и Admin.</p>
      </div>
      <v-btn color="primary" prepend-icon="mdi-account-plus" @click="openCreate">Добавить пользователя</v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" closable class="mb-4" @click:close="error = ''">{{ error }}</v-alert>
    <v-alert v-if="success" type="success" variant="tonal" closable class="mb-4" @click:close="success = ''">{{ success }}</v-alert>

    <v-card border elevation="0" rounded="lg">
      <v-card-text class="d-flex flex-wrap align-center ga-3">
        <v-text-field v-model="search" label="Поиск по имени, логину или email" prepend-inner-icon="mdi-magnify" variant="outlined" density="compact" hide-details clearable class="search-field" />
        <v-select v-model="roleFilter" :items="roleFilters" label="Роль" variant="outlined" density="compact" hide-details clearable class="filter-field" />
        <v-btn icon="mdi-refresh" variant="text" :loading="loading" aria-label="Обновить" @click="loadUsers" />
      </v-card-text>
      <v-divider />
      <v-data-table :headers="headers" :items="filteredUsers" :loading="loading" item-value="id" hover>
        <template #item.full_name="{ item }">
          <div class="font-weight-medium">{{ [item.first_name, item.last_name].filter(Boolean).join(' ') || '—' }}</div>
          <div class="text-caption text-medium-emphasis">{{ item.username }}</div>
        </template>
        <template #item.role="{ item }">
          <v-chip size="small" :color="item.role === 'Admin' ? 'deep-purple' : 'blue'" variant="tonal">{{ item.role }}</v-chip>
        </template>
        <template #item.is_active="{ item }">
          <v-chip size="small" :color="item.is_active ? 'success' : 'error'" variant="tonal">{{ item.is_active ? 'Активен' : 'Отключён' }}</v-chip>
        </template>
        <template #item.actions="{ item }">
          <div class="d-flex justify-end ga-1">
            <v-tooltip text="Редактировать"><template #activator="{ props }"><v-btn v-bind="props" icon="mdi-pencil-outline" size="small" variant="text" @click="openEdit(item)" /></template></v-tooltip>
            <v-tooltip :text="item.is_active ? 'Отключить' : 'Активировать'"><template #activator="{ props }"><v-btn v-bind="props" :icon="item.is_active ? 'mdi-account-cancel-outline' : 'mdi-account-check-outline'" size="small" variant="text" :disabled="item.id === currentUserId" @click="toggleActive(item)" /></template></v-tooltip>
            <v-tooltip text="Удалить"><template #activator="{ props }"><v-btn v-bind="props" icon="mdi-delete-outline" size="small" variant="text" color="error" :disabled="item.id === currentUserId" @click="askDelete(item)" /></template></v-tooltip>
          </div>
        </template>
        <template #no-data><div class="pa-8 text-center text-medium-emphasis">Пользователи не найдены.</div></template>
      </v-data-table>
    </v-card>

    <v-dialog v-model="formDialog" max-width="620" persistent>
      <v-card rounded="lg">
        <v-card-title class="pa-5">{{ editing ? 'Редактирование пользователя' : 'Новый пользователь' }}</v-card-title>
        <v-divider />
        <v-card-text class="pa-5">
          <v-form @submit.prevent="saveUser">
            <v-text-field v-if="!editing" v-model="form.username" label="Имя пользователя *" variant="outlined" :rules="[required]" />
            <v-text-field v-model="form.email" label="Email" type="email" variant="outlined" />
            <v-row dense><v-col cols="12" sm="6"><v-text-field v-model="form.first_name" label="Имя" variant="outlined" /></v-col><v-col cols="12" sm="6"><v-text-field v-model="form.last_name" label="Фамилия" variant="outlined" /></v-col></v-row>
            <v-select v-model="form.role" :items="roles" label="Роль *" variant="outlined" :rules="[required]" />
            <v-text-field v-if="!editing" v-model="form.password" label="Пароль *" type="password" variant="outlined" :rules="[required, minPassword]" />
            <v-switch v-if="editing" v-model="form.is_active" label="Учётная запись активна" color="success" inset />
            <div class="d-flex justify-end ga-2 mt-3"><v-btn variant="text" @click="formDialog = false">Отмена</v-btn><v-btn color="primary" type="submit" :loading="saving">Сохранить</v-btn></div>
          </v-form>
        </v-card-text>
      </v-card>
    </v-dialog>

    <v-dialog v-model="deleteDialog" max-width="440">
      <v-card rounded="lg"><v-card-title>Удалить пользователя?</v-card-title><v-card-text>Учётная запись «{{ selected?.username }}» будет удалена без возможности восстановления.</v-card-text><v-card-actions class="justify-end"><v-btn variant="text" @click="deleteDialog = false">Отмена</v-btn><v-btn color="error" :loading="saving" @click="deleteUser">Удалить</v-btn></v-card-actions></v-card>
    </v-dialog>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { adminUsersApi, type ManagedUser, type UserPayload, type UserRole } from '@/api/adminUsers'
import { getApiError } from '@/api/http'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const currentUserId = computed(() => auth.user?.id)
const users = ref<ManagedUser[]>([])
const loading = ref(false)
const saving = ref(false)
const error = ref('')
const success = ref('')
const search = ref('')
const roleFilter = ref<UserRole | null>(null)
const formDialog = ref(false)
const deleteDialog = ref(false)
const editing = ref(false)
const selected = ref<ManagedUser | null>(null)
const roles = [{ title: 'Staff', value: 'Staff' }, { title: 'Admin', value: 'Admin' }]
const roleFilters = roles
const headers = [
  { title: 'Пользователь', key: 'full_name' },
  { title: 'Email', key: 'email' },
  { title: 'Роль', key: 'role' },
  { title: 'Статус', key: 'is_active' },
  { title: '', key: 'actions', sortable: false, align: 'end' as const },
]
const form = reactive({ username: '', email: '', first_name: '', last_name: '', role: 'Staff' as UserRole, password: '', is_active: true })
const required = (value: string) => !!value || 'Обязательное поле'
const minPassword = (value: string) => value.length >= 8 || 'Минимум 8 символов'
const filteredUsers = computed(() => users.value.filter((u) => {
  const q = search.value.trim().toLowerCase()
  const matchesText = !q || [u.username, u.email, u.first_name, u.last_name].some((v) => (v || '').toLowerCase().includes(q))
  return matchesText && (!roleFilter.value || u.role === roleFilter.value)
}))

async function loadUsers() {
  loading.value = true; error.value = ''
  try { users.value = await adminUsersApi.list() }
  catch (e) { error.value = getApiError(e) }
  finally { loading.value = false }
}
function resetForm() { Object.assign(form, { username: '', email: '', first_name: '', last_name: '', role: 'Staff', password: '', is_active: true }) }
function openCreate() { editing.value = false; selected.value = null; resetForm(); formDialog.value = true }
function openEdit(user: ManagedUser) { editing.value = true; selected.value = user; Object.assign(form, { username: user.username, email: user.email, first_name: user.first_name, last_name: user.last_name, role: user.role === 'Admin' ? 'Admin' : 'Staff', password: '', is_active: user.is_active }); formDialog.value = true }
async function saveUser() {
  saving.value = true; error.value = ''; success.value = ''
  try {
    const payload: UserPayload = { email: form.email, first_name: form.first_name, last_name: form.last_name, role: form.role, is_active: form.is_active }
    if (!editing.value) { payload.username = form.username; payload.password = form.password; await adminUsersApi.create(payload); success.value = 'Пользователь создан.' }
    else if (selected.value) { await adminUsersApi.update(selected.value.id, payload); success.value = 'Данные пользователя обновлены.' }
    formDialog.value = false; await loadUsers()
  } catch (e) { error.value = getApiError(e) }
  finally { saving.value = false }
}
async function toggleActive(user: ManagedUser) {
  error.value = ''; success.value = ''
  try { await adminUsersApi.update(user.id, { is_active: !user.is_active }); success.value = 'Статус пользователя изменён.'; await loadUsers() }
  catch (e) { error.value = getApiError(e) }
}
function askDelete(user: ManagedUser) { selected.value = user; deleteDialog.value = true }
async function deleteUser() {
  if (!selected.value) return
  saving.value = true; error.value = ''
  try { await adminUsersApi.remove(selected.value.id); deleteDialog.value = false; success.value = 'Пользователь удалён.'; await loadUsers() }
  catch (e) { error.value = getApiError(e) }
  finally { saving.value = false }
}
onMounted(loadUsers)
</script>

<style scoped>
.admin-users-page{max-width:1400px;margin:0 auto}.search-field{max-width:420px;min-width:240px}.filter-field{max-width:180px;min-width:140px}
</style>
