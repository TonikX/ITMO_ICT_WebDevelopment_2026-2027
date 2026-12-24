<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { mdiArrowLeft, mdiFlagOutline } from '@mdi/js'
import { user, read, api, errorText } from '../api.js'
import { statuses, dateTime, duration, outcome, inputTime, moscowTime } from '../format.js'
import Modal from '../components/Modal.vue'
import Plan from '../components/Plan.vue'

const router = useRouter()
const id = useRoute().params.id
const path = 'ascents/' + id + '/'
const row = ref(null)
const error = ref('')
const formError = ref('')
const busy = ref(false)
const action = ref('')
const titles = { delete: 'Удалить план', start: 'Подтвердить старт', cancel: 'Отменить восхождение', finish: 'Завершить восхождение' }
const results = [{ value: true, title: outcome(true) }, { value: false, title: outcome(false) }]
const time = ref('')
const leader = ref(null)
const groupSuccess = ref(null)
const note = ref('')
const participants = ref([])
const incident = computed(() => participants.value.some(p => p.incident_type?.trim()))

async function load() {
  action.value = ''
  error.value = ''
  try {
    row.value = await read(path)
  } catch (e) {
    error.value = errorText(e)
  }
}
onMounted(load)

function open(name) {
  action.value = name
  formError.value = ''
  time.value = inputTime(new Date())
  leader.value = null
  groupSuccess.value = null
  note.value = ''
  participants.value = row.value.participants.map(p => ({
    climber: p.climber, individual_success: null, incident_type: '', incident_description: ''
  }))
}

async function submit() {
  let payload = {}
  if (action.value === 'start') {
    if (!leader.value) {
      formError.value = 'Выберите руководителя из состава отделения.'
      return
    }
    payload = { actual_start: moscowTime(time.value), leader: leader.value }
  } else if (action.value === 'finish') {
    if (groupSuccess.value == null || participants.value.some(p => p.individual_success == null)) {
      formError.value = 'Укажите общий результат и результат каждого альпиниста.'
      return
    }
    payload = {
      actual_end: moscowTime(time.value), group_success: groupSuccess.value, group_note: note.value,
      participants: participants.value.map(p => ({ ...p, incident_description: p.incident_type.trim() ? p.incident_description : '' }))
    }
  }
  busy.value = true
  try {
    if (action.value === 'delete') {
      await api.delete(path)
      await router.replace('/ascents')
    } else {
      await api.post(path + action.value + '/', payload)
      await load()
    }
  } catch (e) {
    formError.value = errorText(e)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="stack">
    <RouterLink class="back" to="/ascents"><v-icon :icon="mdiArrowLeft" size="18"/> Все восхождения</RouterLink>
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <template v-else-if="row">
      <div class="toolbar">
        <div><p class="kicker">{{ row.section_name }}, выход №{{ row.id }}</p><h1>{{ row.mountain_name }}</h1></div>
        <span class="status" :class="row.status">{{ statuses[row.status] }}</span>
      </div>
      <div class="panel stack">
        <div><h2>Маршрут</h2><p class="preserve">{{ row.route_description }}</p></div>
        <div class="pair">
          <div class="inset">
            <h3>По плану</h3>
            <dl><dt>Старт</dt><dd>{{ dateTime(row.planned_start) }}</dd>
              <dt>Возвращение</dt><dd>{{ dateTime(row.planned_end) }}</dd>
              <dt>Длительность</dt><dd>{{ duration(row.planned_minutes) }}</dd></dl>
          </div>
          <div class="inset">
            <h3>Фактически</h3>
            <dl><dt>Старт</dt><dd>{{ dateTime(row.actual_start) }}</dd>
              <dt>Возвращение</dt><dd>{{ dateTime(row.actual_end) }}</dd>
              <dt>Длительность</dt><dd>{{ duration(row.actual_minutes) }}</dd></dl>
          </div>
        </div>
        <p class="muted">Время указано по Москве.</p>
        <p v-if="row.status === 'completed'"><strong>{{ row.group_success ? 'Отделение достигло вершины' : 'Отделение не достигло вершины' }}</strong></p>
        <p v-if="user?.is_staff && row.group_note" class="preserve">{{ row.group_note }}</p>
      </div>
      <div class="panel">
        <h2>Участники ({{ row.participants.length }})</h2>
        <div v-for="p in row.participants" :key="p.climber" class="line">
          <div>{{ p.full_name }}
            <small v-if="p.is_leader"><v-icon :icon="mdiFlagOutline" size="16"/> Руководитель</small>
            <small v-if="user?.is_staff && p.incident_type">{{ p.incident_type }}. {{ p.incident_description }}</small>
          </div>
          <span v-if="row.status === 'completed'">{{ outcome(p.individual_success) }}</span>
        </div>
      </div>
      <div v-if="user?.is_staff" class="actions">
        <template v-if="row.status === 'planned'">
          <v-btn @click="open('delete')" color="error" variant="text">Удалить план</v-btn>
          <v-btn @click="open('cancel')" color="error" variant="text">Отменить выход</v-btn>
          <v-btn @click="open('edit')" variant="outlined">Изменить план</v-btn>
          <v-btn @click="open('start')" color="primary">Начать восхождение</v-btn>
        </template>
        <v-btn v-if="row.status === 'active'" @click="open('finish')" color="primary">Записать результаты</v-btn>
      </div>
      <Plan v-if="action === 'edit'" :ascent="row" @close="action = ''" @saved="load"/>
      <Modal v-else-if="action" :title="titles[action]" :busy="busy" :error="formError" :danger="['delete', 'cancel'].includes(action)"
        :submit="action === 'delete' ? 'Удалить' : action === 'cancel' ? 'Да, отменить' : 'Подтвердить'" @close="action = ''" @save="submit">
        <p v-if="action === 'delete'">План выхода на {{ row.mountain_name }} и его состав исчезнут из журнала без возможности восстановления. Если нужна запись в истории, выберите отмену выхода.</p>
        <p v-if="action === 'cancel'">Отменить выход на {{ row.mountain_name }}? Его нельзя будет возобновить.</p>
        <template v-if="action === 'start'">
          <p>Проверьте состав. После старта его нельзя будет изменить.</p>
          <p>{{ row.participants.map(p => p.full_name).join(', ') }}</p>
          <v-select v-model="leader" :items="row.participants" item-title="full_name" item-value="climber" label="Руководитель"/>
          <v-text-field v-model="time" type="datetime-local" label="Старт, МСК" required/>
        </template>
        <template v-if="action === 'finish'">
          <v-text-field v-model="time" type="datetime-local" label="Возвращение, МСК" required/>
          <v-select v-model="groupSuccess" :items="results" label="Результат отделения"/>
          <div v-for="(p, index) in participants" :key="p.climber" class="inset stack">
            <h3>{{ row.participants[index].full_name }}</h3>
            <v-select v-model="p.individual_success" :items="results" label="Личный результат"/>
            <v-text-field v-model="p.incident_type" maxlength="20" label="Вид происшествия, если было"/>
            <v-textarea v-if="p.incident_type.trim()" v-model="p.incident_description" label="Подробности происшествия" rows="2" required/>
          </div>
          <v-textarea v-model="note" :label="incident ? 'Обязательное пояснение по отделению' : 'Пояснение по отделению'" :required="incident" rows="2"/>
        </template>
      </Modal>
    </template>
  </div>
</template>
