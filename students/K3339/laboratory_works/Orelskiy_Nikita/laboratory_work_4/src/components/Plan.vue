<script setup>
import { ref, onMounted } from 'vue'
import { api, read, errorText } from '../api.js'
import { inputTime, moscowTime } from '../format.js'
import Modal from './Modal.vue'

const props = defineProps({ ascent: Object })
const emit = defineEmits(['saved', 'close'])
const row = props.ascent || {}
const plan = ref({
  mountain: row.mountain, section: row.section, route_description: row.route_description || '',
  planned_start: inputTime(row.planned_start), planned_end: inputTime(row.planned_end),
  climbers: row.participants?.map(p => p.climber) || []
})
const sections = ref([])
const mountains = ref([])
const climbers = ref([])
const error = ref('')
const busy = ref(false)

onMounted(async () => {
  try {
    const data = await Promise.all([read('sections/'), read('mountains/'), read('climbers/')])
    sections.value = data[0].map(s => ({ ...s, title: s.name + ', ' + s.club_name }))
    mountains.value = data[1].map(m => ({ ...m, title: m.name + ', ' + m.height_m + ' м' }))
    climbers.value = data[2].map(c => ({ ...c, title: c.full_name + ', ' + c.club_name }))
  } catch (e) {
    error.value = errorText(e)
  }
})

async function save() {
  const values = plan.value
  if (!values.mountain || !values.section || !values.climbers.length) {
    error.value = 'Выберите вершину, отделение и хотя бы одного участника.'
    return
  }
  if (values.planned_end <= values.planned_start) {
    error.value = 'Возвращение должно быть позже старта.'
    return
  }
  busy.value = true
  try {
    const body = {
      ...values, planned_start: moscowTime(values.planned_start), planned_end: moscowTime(values.planned_end)
    }
    const response = row.id ? await api.patch('ascents/' + row.id + '/', body) : await api.post('ascents/', body)
    emit('saved', response.data.id)
  } catch (e) {
    error.value = errorText(e)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <Modal :title="row.id ? 'Изменить план' : 'Новое восхождение'" :busy="busy" :error="error"
    submit="Сохранить" @save="save" @close="$emit('close')">
    <v-autocomplete v-model="plan.mountain" :items="mountains" item-value="id" label="Вершина"/>
    <v-autocomplete v-model="plan.section" :items="sections" item-value="id" label="Отделение"/>
    <v-textarea v-model="plan.route_description" label="Описание маршрута" required rows="2" auto-grow />
    <div class="pair">
      <v-text-field v-model="plan.planned_start" label="Старт, МСК" type="datetime-local" required/>
      <v-text-field v-model="plan.planned_end" label="Возвращение, МСК" type="datetime-local" required/>
    </div>
    <v-autocomplete v-model="plan.climbers" :items="climbers" item-value="id" label="Участники" multiple chips closable-chips />
    <p class="muted">Можно включить альпинистов из разных клубов. Руководителя выберите перед стартом.</p>
  </Modal>
</template>
