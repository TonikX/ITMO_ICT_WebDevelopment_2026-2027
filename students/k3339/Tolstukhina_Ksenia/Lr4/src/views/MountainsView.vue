<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h2>Горы</h2>
      <v-spacer />
      <v-btn v-if="auth.isAdmin" color="#4F10AD" @click="dialog = true" prepend-icon="mdi-plus">Добавить</v-btn>
    </div>
    <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>
    <v-table class="mountains-table">
      <thead>
        <tr><th>Название</th><th>Высота (м)</th><th>Страна</th><th>Район</th></tr>
      </thead>
      <tbody>
        <tr v-for="m in mountains" :key="m.id">
          <td>{{ m.name }}</td>
          <td>{{ m.height }}</td>
          <td>{{ m.country }}</td>
          <td>{{ m.region }}</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="dialog" max-width="500">
      <v-card class="pa-6">
        <h3 class="mb-4">Новая гора</h3>
        <v-text-field v-model="form.name" label="Название" />
        <v-text-field v-model.number="form.height" label="Высота (м)" type="number" />
        <v-text-field v-model="form.country" label="Страна" />
        <v-text-field v-model="form.region" label="Район" />
        <v-alert v-if="formError" type="error" class="mb-3">{{ formError }}</v-alert>
        <v-card-actions>
          <v-spacer />
          <v-btn @click="dialog = false">Отмена</v-btn>
          <v-btn color="#c4ace9" @click="create" :loading="saving">Создать</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<style scoped>
.mountains-table {
  background-color: #e0cff9;
}
.mountains-table :deep(th) {
  background-color: #300571;   
  color: #ffffff;                
}
.mountains-table :deep(td) {
  color: #160c2c;  
}
</style>
<script setup>
import { ref, reactive, onMounted } from 'vue'
import { http } from '@/api/http'
import { RESOURCES } from '@/config'
import { auth } from '@/stores/auth'

const mountains = ref([])
const error = ref('')
const dialog = ref(false)
const saving = ref(false)
const formError = ref('')
const form = reactive({ name: '', height: null, country: '', region: '' })

async function load() {
  error.value = ''
  try {
    const { data } = await http.get(RESOURCES.mountains)
    mountains.value = data.results || data
  } catch (e) {
    error.value = 'Не удалось загрузить горы'
  }
}

async function create() {
  saving.value = true
  formError.value = ''
  try {
    await http.post(RESOURCES.mountains, { ...form })
    dialog.value = false
    Object.assign(form, { name: '', height: null, country: '', region: '' })
    await load()
  } catch (e) {
    formError.value = JSON.stringify(e.response?.data) || 'Ошибка'
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>