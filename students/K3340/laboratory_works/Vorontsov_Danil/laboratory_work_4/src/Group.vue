<script setup>
import { ref, computed, watch } from 'vue'
import { api, run, user, list, busy } from './api'

const props = defineProps({ ascent: Object })
const emit = defineEmits(['refresh'])
const people = ref([])
const participants = ref([])
const selected = ref(null)
watch(() => props.ascent, a => participants.value = a.participants.map(p => participants.value.find(old => old.id === p.id) || { ...p }), { immediate:true })
if (user.value.is_staff) run(async () => people.value = await list('climbers'))
const available = computed(() => people.value.filter(c => !participants.value.some(p => p.climber.id === c.id)))

function change(method, p) {
  if (method === 'DELETE' && !confirm('Исключить участника из группы?')) return
  run(async () => {
    let body
    if (method === 'POST') body = { ascent:props.ascent.id, climber:selected.value }
    if (method === 'PATCH') body = { summit_reached:p.summit_reached, incident:p.incident }
    await api('api/participations/' + (p ? p.id + '/' : ''), method, body)
    selected.value = null
    emit('refresh')
  })
}
</script>

<template>
  <h2>Состав группы</h2>
  <form class="row" v-if="user.is_staff && !ascent.actual_end_at" @submit.prevent="change('POST')">
    <select v-model="selected" required aria-label="Альпинист">
      <option disabled :value="null">Выберите альпиниста</option>
      <option v-for="c in available" :key="c.id" :value="c.id">{{ c.full_name }}</option>
    </select>
    <v-btn type="submit" :disabled="busy || !selected">Добавить в группу</v-btn>
  </form>
  <p v-if="!participants.length">В группе пока нет участников.</p>
  <div class="row person" v-for="p in participants" :key="p.id">
    <b>{{ p.climber.full_name }}</b>
    <select aria-label="Результат" v-model="p.summit_reached" :disabled="!user.is_staff || !ascent.actual_start_at">
      <option :value="null">Нет результата</option>
      <option :value="true">Достиг вершины</option>
      <option :value="false">Не достиг вершины</option>
    </select>
    <input v-if="user.is_staff" v-model="p.incident" placeholder="Происшествие">
    <span v-else>{{ p.incident }}</span>
    <button v-if="user.is_staff" :disabled="busy" @click="change('PATCH',p)">Сохранить</button>
    <button v-if="user.is_staff && !ascent.actual_end_at" class="danger" @click="change('DELETE',p)">Исключить</button>
  </div>
</template>
