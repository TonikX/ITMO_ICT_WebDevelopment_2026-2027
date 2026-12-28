<template>
  <h1 class="mb-3">{{ isTask ? 'Задачи' : 'Проекты' }}</h1>
  <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>
  <v-text-field v-model="number" :label="isTask ? 'Номер задачи' : 'Номер проекта'" clearable />
  <v-select v-model="status" :items="options" label="Статус" clearable />
  <v-text-field v-model="from" type="date" label="Дата начала не раньше" />
  <p v-if="!rows.length">Ничего не найдено.</p>
  <v-card v-for="x in rows" :key="x.id" class="mb-2" :title="`№${x.id} ${x.name}`"
    :subtitle="`${STATUS[x.status]}, начало ${x.start_date}, срок ${x.expected_end_date}`" @click="open(x)">
    <v-card-text v-if="!isTask">
      <v-progress-linear :model-value="progress(x.id)" color="primary" height="8" />
      Выполнено задач: {{ progress(x.id) }}%
    </v-card-text>
  </v-card>
  <v-dialog v-model="dialog" max-width="600">
    <v-card v-if="item" :title="item.name">
      <v-card-text>
        <p>{{ isTask ? `Проект №${item.project}. ${item.description}` : `Заказчик: ${item.customer_info.organization_name || item.customer_info.contact_name}` }}</p>
        <p v-if="item.failure_reason">Причина отставания: {{ item.failure_reason }}</p>
        <template v-if="!isTask">
          <h3 class="mt-3">Задачи</h3>
          <p v-for="t in tasks.filter(t => t.project === item.id)" :key="t.id">№{{ t.id }} {{ t.name }}: {{ STATUS[t.status] }}</p>
        </template>
        <h3 class="mt-3">Исполнители</h3>
        <p v-if="!team.length">Пока не назначены</p>
        <p v-for="m in team" :key="m.employee_id">№{{ m.employee_id }} {{ m.full_name }}, {{ m.position }}, {{ m.department }}</p>
        <v-select v-for="a in own" :key="a.id" :model-value="a.status" :items="options.slice(0, 3)"
          :label="`Мой статус (сотрудник №${a.contract_info.employee})`" @update:model-value="v => setStatus(a, v)" />
        <template v-if="canPropose">
          <v-select v-model="candidate" :items="candidates" label="Предложить свободного сотрудника" />
          <v-btn :disabled="!candidate" color="primary" @click="propose">Предложить</v-btn>
          <p v-for="p in proposed" :key="p.id">Предложен: {{ p.name }} (статус «Принят»)</p>
        </template>
      </v-card-text>
    </v-card>
  </v-dialog>
</template>
<script setup>
import { computed, onMounted, ref } from 'vue'
import { api, session, STATUS, errorText } from '@/api'
const props = defineProps({ kind: String })
const isTask = props.kind === 'tasks', me = session.me
const canPropose = me.is_admin || !!me.managed_department
const options = Object.entries(STATUS).map(([value, title]) => ({ value, title }))
const projects = ref([]), tasks = ref([]), contracts = ref([]), assignments = ref([]), employees = ref([]), team = ref([])
const number = ref(''), status = ref(null), from = ref(''), error = ref('')
const item = ref(null), dialog = ref(false), candidate = ref(null)

const rows = computed(() => (isTask ? tasks : projects).value.filter(x =>
  (!number.value || String(x.id) === number.value.trim()) &&
  (!status.value || x.status === status.value) && (!from.value || x.start_date >= from.value)))
const progress = id => {
  const all = tasks.value.filter(t => t.project === id)
  return all.length ? Math.round(100 * all.filter(t => t.status === 'completed').length / all.length) : 0
}
const mine = id => me.employees.some(e => e.id === id)
const own = computed(() => !isTask ? [] : assignments.value.filter(a => a.task === item.value?.id &&
  mine(a.contract_info.employee) && ['in_progress', 'completed', 'suspended'].includes(a.status)))
const taken = computed(() => isTask
  ? assignments.value.filter(a => a.task === item.value?.id).map(a => a.contract_info.employee)
  : contracts.value.filter(c => c.project === item.value?.id).map(c => c.employee))
const candidates = computed(() => employees.value
  .filter(e => !e.end_date && !taken.value.includes(e.id) && (me.is_admin || e.department === me.managed_department?.id))
  .map(e => ({ value: e.id, title: `№${e.id} ${e.full_name} (проектов: ${contracts.value.filter(c => c.employee === e.id && c.status === 'in_progress').length})` })))
const proposed = computed(() => (isTask
  ? assignments.value.filter(a => a.task === item.value?.id).map(a => ({ id: a.id, status: a.status, emp: a.contract_info.employee_info }))
  : contracts.value.filter(c => c.project === item.value?.id).map(c => ({ id: c.id, status: c.status, emp: c.employee_info })))
  .filter(p => p.status === 'accepted').map(p => ({ id: p.id, name: p.emp.full_name })))

async function load() {
  const urls = ['projects', 'tasks', 'project-contracts', 'task-assignments', 'employees']
  const res = await Promise.all(urls.map(u => api.get(`/api/${u}/`)))
  ;[projects.value, tasks.value, contracts.value, assignments.value, employees.value] = res.map(r => r.data)
}
async function run(action) {
  error.value = ''
  try { await action() } catch (e) { error.value = errorText(e); dialog.value = false }
}
const open = x => run(async () => {
  item.value = x; candidate.value = null; team.value = []
  team.value = (await api.get(`/api/${props.kind}/${x.id}/team/`)).data
  dialog.value = true
})
const setStatus = (a, value) => run(async () => {
  await api.patch(`/api/task-assignments/${a.id}/`, { status: value }); await load()
})
const propose = () => run(async () => {
  await api.post(`/api/${props.kind}/${item.value.id}/propose/`, { employee: candidate.value })
  candidate.value = null; await load()
})
onMounted(() => run(load))
</script>
