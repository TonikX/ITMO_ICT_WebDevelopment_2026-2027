<template>
  <v-container class="py-6">
    <PageHeader title="Читальные залы" subtitle="Номер, название и вместимость зала">
      <v-btn color="primary" prepend-icon="mdi-plus" @click="form.start()">Добавить зал</v-btn>
    </PageHeader>

    <v-card>
      <v-data-table :headers="headers" :items="library.rooms" :loading="loading" items-per-page="25">
        <template #item.actions="{ item }">
          <div class="d-flex justify-end ga-1">
            <v-btn size="small" variant="text" prepend-icon="mdi-account-group" @click="showReaders(item)">Читатели</v-btn>
            <v-btn icon="mdi-pencil" size="small" variant="text" title="Изменить" @click="form.start(item, item.id)" />
            <v-btn icon="mdi-delete" size="small" variant="text" color="error" title="Удалить" @click="askDelete(item)" />
          </div>
        </template>
      </v-data-table>
    </v-card>

    <FormDialog
      v-model="form.open.value"
      :title="form.editingId.value ? 'Изменить зал' : 'Новый зал'"
      :loading="form.loading.value"
      :error="form.error.value"
      @submit="save"
    >
      <v-text-field v-model="form.data.value.room_number" label="Номер зала" :rules="[required]" :error-messages="form.errors.value.room_number" />
      <v-text-field v-model="form.data.value.name" label="Название" :rules="[required]" :error-messages="form.errors.value.name" />
      <v-text-field v-model.number="form.data.value.capacity" label="Вместимость, чел." type="number" min="1" :rules="[required]" :error-messages="form.errors.value.capacity" />
    </FormDialog>

    <!-- GET /api/rooms/{id}/readers/ — зал и его читатели (1:N) -->
    <v-dialog v-model="readersDialog" max-width="720">
      <v-card>
        <v-card-title class="pt-4 px-6">{{ roomReaders?.name }}</v-card-title>
        <v-card-subtitle class="px-6">Активные читатели, закреплённые за залом</v-card-subtitle>
        <v-card-text class="px-6">
          <v-progress-linear v-if="!roomReaders" indeterminate />
          <v-table v-else density="compact">
            <thead><tr><th>Билет</th><th>ФИО</th><th>Телефон</th></tr></thead>
            <tbody>
              <tr v-for="r in roomReaders.readers" :key="r.id">
                <td>{{ r.ticket_number }}</td>
                <td><router-link :to="`/readers/${r.id}`">{{ r.full_name }}</router-link></td>
                <td>{{ r.phone }}</td>
              </tr>
              <tr v-if="!roomReaders.readers.length"><td colspan="3" class="text-medium-emphasis">Нет читателей</td></tr>
            </tbody>
          </v-table>
        </v-card-text>
        <v-card-actions class="px-6 pb-4"><v-spacer /><v-btn @click="readersDialog = false">Закрыть</v-btn></v-card-actions>
      </v-card>
    </v-dialog>

    <ConfirmDialog
      v-model="deleteDialog"
      :text="`Удалить зал «${toDelete?.name}»? Зал, к которому привязаны читатели или книги, удалить нельзя.`"
      confirm-text="Удалить"
      :loading="deleting"
      @confirm="remove"
    />
  </v-container>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import FormDialog from '@/components/FormDialog.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import http from '@/api/http'
import { required, useForm } from '@/composables/useForm'
import { useLibraryStore } from '@/stores/library'
import { useNotifyStore } from '@/stores/notify'

const library = useLibraryStore()
const notify = useNotifyStore()
const loading = ref(true)

const headers = [
  { title: '№', key: 'room_number' },
  { title: 'Название', key: 'name' },
  { title: 'Вместимость', key: 'capacity', align: 'end' },
  { title: '', key: 'actions', sortable: false, align: 'end' },
]

const form = useForm(() => ({ room_number: '', name: '', capacity: 20 }))

async function save() {
  const id = form.editingId.value
  const ok = await form.submit(
    (data) => (id ? http.put(`/api/rooms/${id}/`, data) : http.post('/api/rooms/', data)),
    id ? 'Зал изменён' : 'Зал добавлен',
  )
  if (ok) library.load('rooms')
}

const readersDialog = ref(false)
const roomReaders = ref(null)
async function showReaders(room) {
  roomReaders.value = null
  readersDialog.value = true
  try {
    roomReaders.value = (await http.get(`/api/rooms/${room.id}/readers/`)).data
  } catch (e) {
    notify.error(e)
    readersDialog.value = false
  }
}

const deleteDialog = ref(false)
const toDelete = ref(null)
const deleting = ref(false)
function askDelete(item) {
  toDelete.value = item
  deleteDialog.value = true
}
async function remove() {
  deleting.value = true
  try {
    await http.delete(`/api/rooms/${toDelete.value.id}/`)
    notify.success('Зал удалён')
    library.load('rooms')
    deleteDialog.value = false
  } catch (e) {
    notify.error(e)
  } finally {
    deleting.value = false
  }
}

onMounted(async () => {
  try {
    await library.load('rooms')
  } catch (e) {
    notify.error(e)
  } finally {
    loading.value = false
  }
})
</script>
