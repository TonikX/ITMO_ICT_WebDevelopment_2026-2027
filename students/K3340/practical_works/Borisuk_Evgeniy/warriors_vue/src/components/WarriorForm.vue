<script setup>
import { reactive, ref } from 'vue'

const emit = defineEmits(['created'])
const form = reactive({ name: '', race: '' })
const saving = ref(false)
const error = ref('')
const races = [
  { title: 'Студент', value: 's' },
  { title: 'Разработчик', value: 'd' },
  { title: 'Тимлид', value: 't' },
]

async function submit() {
  error.value = ''
  saving.value = true
  try {
    const response = await fetch('http://localhost:8000/warrior/create1', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: form.name.trim(), race: form.race }),
    })
    if (!response.ok) {
      const details = await response.json().catch(() => null)
      throw new Error(details ? JSON.stringify(details) : `Ошибка сервера ${response.status}`)
    }
    form.name = ''
    form.race = ''
    emit('created')
  } catch (requestError) {
    error.value = requestError instanceof TypeError
      ? 'Не удалось связаться с сервером. Проверьте адрес backend и CORS.'
      : requestError.message
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <v-card variant="outlined">
    <v-card-title>Создать воина</v-card-title>
    <v-card-text>
      <v-form @submit.prevent="submit">
        <v-text-field v-model="form.name" label="Имя" maxlength="120" required />
        <v-select v-model="form.race" :items="races" label="Раса" required />
        <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>
        <v-btn type="submit" color="deep-purple" :loading="saving" :disabled="saving">Создать</v-btn>
      </v-form>
    </v-card-text>
  </v-card>
</template>
