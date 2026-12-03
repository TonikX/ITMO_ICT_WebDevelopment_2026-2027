<script setup>
import { reactive, ref } from 'vue'
import { api, errorText } from '../api'

const emit = defineEmits(['saved'])
const values = reactive({ name: '', race: 's', level: 0 })
const busy = ref(false)
const error = ref('')

async function create() {
  if (busy.value) return
  busy.value = true
  error.value = ''
  try {
    await api.post('/war/warriors/list/', values)
    values.name = ''
    emit('saved')
  } catch (err) {
    error.value = errorText(err)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <p v-if="error" class="error">
    {{ error }}
  </p>
  <form @submit.prevent="create">
    <label>
      Имя
      <input v-model="values.name" required maxlength="120" :disabled="busy">
    </label>
    <label>
      Тип
      <select v-model="values.race" :disabled="busy">
        <option value="s">
          Студент
        </option>
        <option value="d">
          Разработчик
        </option>
        <option value="t">
          Тимлид
        </option>
      </select>
    </label>
    <label>
      Уровень
      <input v-model.number="values.level" type="number" step="1" required :disabled="busy">
    </label>
    <button :disabled="busy">
      {{ busy ? 'Сохранение...' : 'Добавить воина' }}
    </button>
  </form>
</template>
