<script setup>
import { onMounted, ref } from 'vue'
import { errorText, list } from '../api'
import EditDialog from './EditDialog.vue'

const props = defineProps({ resource: String, title: String, headers: Array, fields: Array, detailPath: String })
const items = ref([])
const loading = ref(false)
const error = ref('')
const dialog = ref(false)
const record = ref({})
const search = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try {
    items.value = await list(props.resource)
  } catch (err) {
    error.value = errorText(err)
  } finally {
    loading.value = false
  }
}

function edit(item = {}) {
  record.value = item
  dialog.value = true
}

onMounted(load)
</script>

<template>
  <v-alert v-if="error" type="error" class="mb-4">
    {{ error }}
    <v-btn variant="text" @click="load">
      Повторить
    </v-btn>
  </v-alert>
  <v-card>
    <div class="d-flex align-center ga-4 pa-4 flex-wrap">
      <v-text-field
        v-model="search"
        label="Поиск"
        prepend-inner-icon="mdi-magnify"
        hide-details
        style="max-width: 360px"
      />
      <v-spacer />
      <v-btn color="primary" prepend-icon="mdi-plus" :disabled="loading" @click="edit()">
        Добавить
      </v-btn>
    </div>
    <v-data-table
      :headers="[...headers, { title: 'Действия', key: 'actions', sortable: false }]"
      :items="items"
      :search="search"
      :loading="loading"
    >
      <template #item.actions="{ item }">
        <v-btn variant="text" size="small" :to="`${detailPath}/${item.id}`">
          Открыть
        </v-btn>
        <v-btn variant="text" size="small" @click="edit(item)">
          Изменить
        </v-btn>
      </template>
    </v-data-table>
  </v-card>
  <EditDialog
    v-model="dialog"
    :resource="resource"
    :fields="fields"
    :record="record"
    :title="`${record.id ? 'Изменить' : 'Добавить'}: ${title}`"
    @saved="load"
  />
</template>
