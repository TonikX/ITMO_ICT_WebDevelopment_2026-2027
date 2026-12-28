<template>
  <v-select v-model="f.kind" :items="kinds" label="Кого добавить" />
  <v-text-field v-model="f.number" label="Номер сотрудника / заказчика / отдела" />
  <v-text-field v-model="f.username" label="Существующий логин (для руководителя или второй должности)" />
  <v-btn color="primary" @click="create">Сохранить</v-btn>
  <v-alert v-if="message" class="my-3">{{ message }}</v-alert>
  <v-list>
    <v-list-item v-for="u in users" :key="u.id" :title="u.username" :subtitle="u.active ? 'Активен' : 'Ожидает первого входа'">
      <template #append>
        <v-btn variant="text" @click="reset(u)">Сбросить пароль</v-btn>
        <v-btn variant="text" color="error" @click="removing = u.id === removing ? remove(u) : u.id">
          {{ removing === u.id ? 'Точно удалить' : 'Удалить' }}</v-btn>
      </template>
    </v-list-item>
  </v-list>
</template>
<script setup>
import { onMounted, reactive, ref } from 'vue'
import { api, errorText } from '@/api'
const users = ref([]), message = ref(''), removing = ref(null)
const f = reactive({ kind: 'emp', number: '', username: '' })
const kinds = [{ value: 'emp', title: 'Сотрудник' }, { value: 'cust', title: 'Заказчик' }, { value: 'manager', title: 'Руководитель отдела' }]
async function run(action) {
  try { await action(); users.value = (await api.get('/api/accounts/')).data }
  catch (e) { message.value = errorText(e) }
}
const show = d => message.value = d.code ? `Логин ${d.username}, код активации: ${d.code}` : `Привязано к ${d.username}`
const create = () => run(async () => show((await api.post('/api/accounts/', f)).data))
const reset = u => run(async () => show((await api.post(`/api/accounts/${u.id}/reset/`)).data))
function remove(u) { run(() => api.delete(`/api/accounts/${u.id}/`)); return null }
onMounted(() => run(async () => {}))
</script>
