<template>
  <v-alert v-if="error" type="error">{{ error }}</v-alert>
  <v-text-field v-model="number" label="Поиск по номеру сотрудника" clearable />
  <v-text-field v-model="project" label="Фильтр по номеру проекта" clearable />
  <v-select v-if="me.is_admin" v-model="department" :items="departments" item-title="name" item-value="id" label="Отдел" clearable />
  <p v-if="!rows.length">Сотрудники не найдены.</p>
  <v-card v-for="e in rows" :key="e.id" class="mb-3" :title="`№${e.id} ${e.full_name}`"
    :subtitle="`${e.position_info.title}, ${e.department_info.name}`">
    <v-card-text>
      <p v-if="!e.contracts.length">Без проектов</p>
      <div v-for="c in e.contracts" :key="c.id" class="mb-2">
        <b>Проект №{{ c.project }} «{{ c.project_info.name }}»</b>: договор — {{ STATUS[c.status] }},
        проект — {{ STATUS[c.project_info.status] }}
        <div v-for="a in assignments.filter(x => x.contract === c.id)" :key="a.id" class="ml-4">
          Задача №{{ a.task }} «{{ a.task_info.name }}»: {{ STATUS[a.status] }}
        </div>
      </div>
    </v-card-text>
  </v-card>
</template>
<script setup>
import { computed, onMounted, ref } from 'vue'
import { api, session, STATUS, errorText } from '@/api'
const me = session.me, error = ref(''), number = ref(''), project = ref(''), department = ref(null)
const employees = ref([]), contracts = ref([]), assignments = ref([]), departments = ref([])
const rows = computed(() => employees.value
  .filter(e => me.is_admin || e.department === me.managed_department.id)
  .filter(e => !number.value || String(e.id) === number.value.trim())
  .filter(e => !department.value || e.department === department.value)
  .map(e => ({ ...e, contracts: contracts.value.filter(c => c.employee === e.id) }))
  .filter(e => !project.value || e.contracts.some(c => String(c.project) === project.value.trim())))
onMounted(async () => {
  try {
    const res = await Promise.all(['employees', 'project-contracts', 'task-assignments', 'departments']
      .map(u => api.get(`/api/${u}/`)))
    ;[employees.value, contracts.value, assignments.value, departments.value] = res.map(r => r.data)
  } catch (e) { error.value = errorText(e) }
})
</script>
