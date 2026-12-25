<script setup>
import { computed, onMounted, ref } from 'vue'
import { api, errorText } from '../api'
import { statuses, statusLabel, entryPayload } from '../library'

const entries = ref([]), filter = ref(null), loading = ref(true), error = ref(''), message = ref('')
const dialog = ref(false), form = ref(null), saving = ref(false), formError = ref('')
const pendingDelete = ref(null)
const visible = computed(() => filter.value ? entries.value.filter(e=>e.status===filter.value) : entries.value)
const totalMinutes = computed(() => entries.value.reduce((sum,e)=>sum+e.minutes,0))
async function load() {
  loading.value = true; error.value = ''
  try { entries.value = (await api.get('/api/library/')).data }
  catch(e) { error.value = errorText(e) } finally { loading.value=false }
}
function edit(entry) { form.value={...entry}; formError.value=''; dialog.value=true }
async function save() {
  saving.value=true; formError.value=''
  try {
    await api.patch(`/api/library/${form.value.id}/`, entryPayload(form.value))
    dialog.value=false; message.value='Запись сохранена.'; await load()
  } catch(e) { formError.value=e.response ? errorText(e) : e.message }
  finally { saving.value=false }
}
async function remove() {
  if (!pendingDelete.value) return
  saving.value=true; error.value=''
  try { await api.delete(`/api/library/${pendingDelete.value.id}/`); pendingDelete.value=null; message.value='Запись удалена.'; await load() }
  catch(e) { error.value=errorText(e); pendingDelete.value=null } finally { saving.value=false }
}
onMounted(load)
</script>
<template>
  <div class="page-heading"><div><h1>Моя библиотека</h1><p class="subtitle">Игр: {{ entries.length }} · Игровое время: {{ totalMinutes }} мин.</p></div>
    <v-btn to="/" color="primary">Добавить игру</v-btn></div>
  <v-alert v-if="message" type="success" class="mb-4" closable @click:close="message=''">{{ message }}</v-alert>
  <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
  <div class="panel">
    <v-select v-model="filter" :items="statuses" label="Статус прохождения" clearable style="max-width:320px" />
    <v-progress-linear v-if="loading" indeterminate color="primary" />
    <v-table v-else-if="visible.length"><thead><tr><th>Игра / платформа</th><th>Статус</th><th>Минуты</th><th>Оценка</th><th>Завершена</th><th>Действия</th></tr></thead>
      <tbody><tr v-for="entry in visible" :key="entry.id">
        <td><strong>{{entry.game_title}}</strong><div class="text-caption text-medium-emphasis">{{entry.platform_name}}</div></td>
        <td><v-chip size="small" :color="entry.status==='completed'?'primary':'secondary'">{{statusLabel(entry.status)}}</v-chip></td>
        <td>{{entry.minutes}}</td><td>{{entry.rating ?? '—'}}</td><td>{{entry.completed_on || '—'}}</td>
        <td><v-btn size="small" variant="text" color="secondary" @click="edit(entry)">Изменить</v-btn><v-btn size="small" variant="text" color="error" @click="pendingDelete=entry">Удалить</v-btn></td>
      </tr></tbody>
    </v-table>
    <p v-else-if="!error" class="py-6 text-medium-emphasis">Нет записей. <RouterLink to="/">Перейти в каталог</RouterLink>.</p>
  </div>
  <v-dialog v-model="dialog" max-width="480" :persistent="saving"><v-card v-if="form" class="pa-5">
    <h2 class="section-title">{{form.game_title}}</h2>
    <form @submit.prevent="save">
      <v-select v-model="form.status" :items="statuses" label="Статус" />
      <v-text-field v-model="form.minutes" label="Игровое время (мин.)" type="number" min="0" step="1" required />
      <v-text-field v-model="form.rating" label="Оценка от 1 до 10 (необязательно)" type="number" min="1" max="10" step="1" />
      <v-text-field v-if="form.status==='completed'" v-model="form.completed_on" label="Дата завершения" type="date" :min="form.added_on" required />
      <v-alert v-if="formError" type="error" class="mb-4">{{formError}}</v-alert>
      <div class="d-flex justify-end ga-2"><v-btn variant="text" :disabled="saving" @click="dialog=false">Отмена</v-btn><v-btn type="submit" color="primary" :loading="saving">Сохранить</v-btn></div>
    </form>
  </v-card></v-dialog>
  <v-dialog :model-value="!!pendingDelete" max-width="420" @update:model-value="v=>{if(!v&&!saving)pendingDelete=null}" :persistent="saving"><v-card class="pa-5">
    <h2 class="section-title">Удалить из библиотеки?</h2><p class="mb-4">{{pendingDelete?.game_title}}</p>
    <div class="d-flex justify-end ga-2"><v-btn variant="text" :disabled="saving" @click="pendingDelete=null">Отмена</v-btn><v-btn color="error" :loading="saving" @click="remove">Удалить</v-btn></div>
  </v-card></v-dialog>
</template>
