<template>
  <v-container>
    <h2 class="mb-4">Создание восхождения</h2>
    <v-card class="pa-6" max-width="700">
      <v-select v-model="form.mountain" :items="mountains" item-title="name" item-value="id" label="Гора" />
      <v-select v-model="form.status" :items="statuses" item-title="name" item-value="id" label="Статус" />
      <v-text-field v-model="form.route_description" label="Маршрут" />
      <v-text-field v-model.number="form.duration_hours" label="Продолжительность (ч)" type="number" />
      <v-text-field v-model="form.planned_start" label="Планируемое начало" type="datetime-local" />
      <v-text-field v-model="form.planned_end" label="Планируемое завершение" type="datetime-local" />

      <v-select
        v-model="form.participants"
        :items="climbers"
        item-title="full_name"
        item-value="id"
        label="Участники"
        multiple
        chips
      />

      <v-select
        v-model="form.leader"
        :items="selectedClimbers"
        item-title="full_name"
        item-value="id"
        label="Лидер группы"
        :disabled="!form.participants.length"
        clearable
      />

      <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>
      <v-btn color="#4F10AD" @click="submit" :loading="saving">Создать</v-btn>
    </v-card>
  </v-container>
</template>

<script setup>
import { reactive, ref, computed, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { http } from '@/api/http'
import { RESOURCES } from '@/config'

const router = useRouter()
const mountains = ref([])
const statuses = ref([])
const climbers = ref([])
const error = ref('')
const saving = ref(false)

const form = reactive({
  mountain: null,
  status: null,
  route_description: '',
  duration_hours: null,
  planned_start: '',
  planned_end: '',
  participants: [],
  leader: null,
})

const selectedClimbers = computed(() =>
  climbers.value.filter((c) => form.participants.includes(c.id))
)

watch(() => form.participants, (val) => {
  if (form.leader && !val.includes(form.leader)) form.leader = null
})

onMounted(async () => {
  try {
    const [m, s, c] = await Promise.all([
      http.get(RESOURCES.mountains),
      http.get(RESOURCES.statuses),
      http.get(RESOURCES.climbers),
    ])
    mountains.value = m.data.results || m.data
    statuses.value  = s.data.results || s.data
    climbers.value  = c.data.results || c.data
  } catch (e) {
    error.value = 'Не удалось загрузить справочники'
  }
})

async function submit() {
  saving.value = true
  error.value = ''
  try {
    const { participants, leader, ...ascentPayload } = form
    const { data: ascent } = await http.post(RESOURCES.ascents, ascentPayload)

    for (const userId of participants) {
      await http.post(RESOURCES.participants, {
        ascent: ascent.id,
        user_id: userId,
        is_leader: userId === leader,
      })
    }
    router.push(`/ascents/${ascent.id}`)
  } catch (e) {
    error.value = JSON.stringify(e.response?.data) || e.message || 'Ошибка создания'
  } finally {
    saving.value = false
  }
}
</script>