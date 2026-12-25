<script setup>
import { ref } from 'vue'
import { api, load, termId } from '../api'
const props = defineProps({
  resource: String,
  title: String,
  fields: Object,
  rows: Array,
  defaults: Object,
  custom: Boolean,
})
const emit = defineEmits(['saved'])
const draft = ref({}),
  open = ref(false),
  error = ref(''),
  busy = ref(false)
function edit(row = {}) {
  draft.value = { ...props.defaults, ...row }
  error.value = ''
  open.value = true
}
defineExpose({ edit })
function display(row, key, field) {
  const value = row[key]
  return field.options ? field.options.find(([id]) => id === value)?.[1] || '—' : value
}
async function save(remove = false) {
  if (remove && !confirm('Удалить запись и связанные с ней данные?')) return
  const id = draft.value.id
  const data = { ...props.defaults }
  for (const key of Object.keys(props.fields)) data[key] = draft.value[key] ?? null
  busy.value = true
  error.value = ''
  try {
    const row = await api(
      '/' + props.resource + '/' + (id ? id + '/' : ''),
      remove ? 'DELETE' : id ? 'PATCH' : 'POST',
      remove ? undefined : data,
    )
    if (props.resource === 'terms' && row) termId.value = row.id
    const key = props.resource === 'assignments' ? 'terms' : props.resource
    await load(key)
    open.value = false
    emit('saved', row)
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>
<template>
  <section v-if="!custom" class="panel">
    <div class="row">
      <h2>{{ title }}</h2>
      <v-btn @click="edit()">Добавить</v-btn>
    </div>
    <div v-if="rows.length" class="scroll">
      <table>
        <thead>
          <tr>
            <th v-for="(f, key) in fields" :key="key">{{ f.label }}</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in rows" :key="row.id">
            <td v-for="(f, key) in fields" :key="key">{{ display(row, key, f) }}</td>
            <td><button class="link" @click="edit(row)">Изменить</button></td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else>Записей пока нет</p>
  </section>
  <v-dialog v-model="open" max-width="460" :persistent="busy">
    <form class="panel stack" @submit.prevent="save()">
      <h2>{{ title }}</h2>
      <label v-for="(f, key) in fields" :key="key"
        >{{ f.label }}
        <select v-if="f.options" v-model="draft[key]" :required="!f.optional">
          <option v-if="!f.optional" disabled value="">Выберите</option>
          <option v-else :value="null">
            Не назначен
          </option>
          <option v-for="[id, name] in f.options" :key="id" :value="id">{{ name }}</option>
        </select>
        <input
          v-else
          v-model.trim="draft[key]"
          :type="f.type || 'text'"
          :min="f.type === 'number' ? 1 : undefined"
          required
        />
      </label>
      <p v-if="error" role="alert">{{ error }}</p>
      <div class="row">
        <v-btn type="submit" :loading="busy">Сохранить</v-btn>
        <v-btn variant="text" :disabled="busy" @click="open = false">Отмена</v-btn>
        <v-btn v-if="draft.id" color="#ae2935" variant="text" :disabled="busy" @click="save(true)"
          >Удалить</v-btn
        >
      </div>
    </form>
  </v-dialog>
</template>
