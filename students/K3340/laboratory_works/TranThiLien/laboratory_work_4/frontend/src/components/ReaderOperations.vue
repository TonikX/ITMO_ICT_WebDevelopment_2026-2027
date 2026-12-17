<template>
  <!-- POST /api/readers/ — записать нового читателя; PATCH /api/readers/{id}/ — правка данных -->
  <FormDialog
    v-model="form.open.value"
    :title="form.editingId.value ? 'Изменить данные читателя' : 'Записать нового читателя'"
    :submit-text="form.editingId.value ? 'Сохранить' : 'Записать'"
    :loading="form.loading.value"
    :error="form.error.value"
    width="720"
    @submit="saveReader"
  >
    <v-row dense>
      <v-col cols="12" sm="6">
        <v-text-field v-model="f.ticket_number" label="Номер читательского билета" :disabled="!!form.editingId.value"
          :hint="form.editingId.value ? 'Меняется при перерегистрации' : ''" persistent-hint
          :rules="[required]" :error-messages="e.ticket_number" />
      </v-col>
      <v-col cols="12" sm="6">
        <v-select v-model="f.current_room" :items="roomItems" label="Зал" :disabled="!!form.editingId.value"
          :hint="form.editingId.value ? 'Меняется операцией «Перевести в другой зал»' : ''" persistent-hint
          :rules="[required]" :error-messages="e.current_room" />
      </v-col>
      <v-col cols="12">
        <v-text-field v-model="f.full_name" label="ФИО" :rules="[required]" :error-messages="e.full_name" />
      </v-col>
      <v-col cols="12" sm="6">
        <v-text-field v-model="f.passport_number" label="Номер паспорта" :rules="[required]" :error-messages="e.passport_number" />
      </v-col>
      <v-col cols="12" sm="6">
        <v-text-field v-model="f.birth_date" label="Дата рождения" type="date" :rules="[required]" :error-messages="e.birth_date" />
      </v-col>
      <v-col cols="12">
        <v-text-field v-model="f.address" label="Адрес" :rules="[required]" :error-messages="e.address" />
      </v-col>
      <v-col cols="12" sm="6">
        <v-text-field v-model="f.phone" label="Телефон" :rules="[required]" :error-messages="e.phone" />
      </v-col>
      <v-col cols="12" sm="6">
        <v-select v-model="f.education" :items="EDUCATION" label="Образование" :rules="[required]" :error-messages="e.education" />
      </v-col>
      <v-col cols="12" sm="6">
        <v-checkbox v-model="f.has_academic_degree" label="Учёная степень" hide-details />
      </v-col>
      <v-col v-if="!form.editingId.value" cols="12" sm="6">
        <v-text-field v-model="f.registration_date" label="Дата записи" type="date" :error-messages="e.registration_date" />
      </v-col>
    </v-row>
  </FormDialog>

  <!-- POST /api/readers/{id}/move/ -->
  <FormDialog v-model="move.open.value" title="Перевести читателя в другой зал" :subtitle="reader?.full_name" submit-text="Перевести" :loading="move.loading.value" :error="move.error.value" @submit="saveMove">
    <v-text-field :model-value="reader && library.roomTitle(reader.current_room)" label="Текущий зал" disabled />
    <v-select v-model="move.data.value.room" :items="roomItems.filter((r) => r.value !== reader?.current_room)" label="Новый зал" :rules="[required]" :error-messages="move.errors.value.room" />
  </FormDialog>

  <!-- POST /api/readers/{id}/reregister/ -->
  <FormDialog v-model="rereg.open.value" title="Перерегистрация читателя" :subtitle="reader?.full_name" submit-text="Перерегистрировать" :loading="rereg.loading.value" :error="rereg.error.value" @submit="saveRereg">
    <v-text-field :model-value="reader?.ticket_number" label="Текущий номер билета" disabled />
    <v-text-field v-model="rereg.data.value.ticket_number" label="Новый номер билета" :rules="[required]" :error-messages="rereg.errors.value.ticket_number" />
  </FormDialog>

  <!-- DELETE /api/readers/{id}/ — выписка (мягкое удаление) -->
  <ConfirmDialog
    v-model="excludeDialog"
    title="Выписать читателя"
    :text="`Выписать читателя ${reader?.full_name}? Статус станет «Исключён», запись и история сохранятся.`"
    confirm-text="Выписать"
    :loading="excluding"
    @confirm="exclude"
  />
</template>

<script setup>
import { computed, ref } from 'vue'
import FormDialog from '@/components/FormDialog.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import http from '@/api/http'
import { required, useForm } from '@/composables/useForm'
import { useLibraryStore } from '@/stores/library'
import { useNotifyStore } from '@/stores/notify'
import { EDUCATION, today } from '@/utils/format'

/** Диалоги всех операций с читателем. Открываются методами через ref компонента. */
const emit = defineEmits(['changed'])
const library = useLibraryStore()
const notify = useNotifyStore()
const reader = ref(null)

const roomItems = computed(() => library.rooms.map((r) => ({ value: r.id, title: library.roomTitle(r.id) })))

const form = useForm(() => ({
  ticket_number: '', full_name: '', passport_number: '', birth_date: '', address: '', phone: '',
  education: 'secondary', has_academic_degree: false, current_room: null, registration_date: today(),
}))
const f = computed(() => form.data.value)
const e = computed(() => form.errors.value)

const PERSONAL = ['full_name', 'passport_number', 'birth_date', 'address', 'phone', 'education', 'has_academic_degree']

function openCreate() {
  reader.value = null
  form.start()
}
function openEdit(r) {
  reader.value = r
  form.start({ ...r }, r.id)
}
async function saveReader() {
  const id = form.editingId.value
  const result = await form.submit(
    (d) => (id
      ? http.patch(`/api/readers/${id}/`, Object.fromEntries(PERSONAL.map((k) => [k, d[k]])))
      : http.post('/api/readers/', d)),
    id ? 'Данные читателя сохранены' : 'Читатель записан в библиотеку',
  )
  if (result) emit('changed', result.data)
}

const move = useForm(() => ({ room: null }))
function openMove(r) {
  reader.value = r
  move.start()
}
async function saveMove() {
  const result = await move.submit((d) => http.post(`/api/readers/${reader.value.id}/move/`, d), 'Читатель переведён в другой зал')
  if (result) emit('changed', result.data)
}

const rereg = useForm(() => ({ ticket_number: '' }))
function openReregister(r) {
  reader.value = r
  rereg.start()
}
async function saveRereg() {
  const result = await rereg.submit((d) => http.post(`/api/readers/${reader.value.id}/reregister/`, d), 'Перерегистрация выполнена')
  if (result) emit('changed', result.data)
}

const excludeDialog = ref(false)
const excluding = ref(false)
function openExclude(r) {
  reader.value = r
  excludeDialog.value = true
}
async function exclude() {
  excluding.value = true
  try {
    await http.delete(`/api/readers/${reader.value.id}/`)
    notify.success('Читатель выписан')
    excludeDialog.value = false
    emit('changed')
  } catch (err) {
    notify.error(err)
  } finally {
    excluding.value = false
  }
}

defineExpose({ openCreate, openEdit, openMove, openReregister, openExclude })
</script>
