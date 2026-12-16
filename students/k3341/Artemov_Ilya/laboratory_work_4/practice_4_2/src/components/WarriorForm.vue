<script setup>
import { reactive, watch } from 'vue'

const props = defineProps({ busy: Boolean, createdId: { type: Number, default: 0 } })
const emit = defineEmits(['create'])
const initial = { name: '', race: 's', level: 0 }
const form = reactive({ ...initial })
watch(() => props.createdId, () => Object.assign(form, initial))
</script>

<template>
  <h2>Добавить воина</h2>
  <form @submit.prevent="emit('create', { ...form })">
    <label>Имя <input v-model.trim="form.name" :disabled="busy" maxlength="120" required></label>
    <label>Раса
      <select v-model="form.race" :disabled="busy">
        <option value="s">Студент</option>
        <option value="d">Разработчик</option>
        <option value="t">Тимлид</option>
      </select>
    </label>
    <label>Уровень <input v-model.number="form.level" :disabled="busy" type="number" min="0" required></label>
    <button type="submit" :disabled="busy || !form.name">Создать</button>
  </form>
</template>
