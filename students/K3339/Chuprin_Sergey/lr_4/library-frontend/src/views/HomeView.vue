<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const booksCount = ref(null)
const error = ref('')

onMounted(async () => {
  try {
    const response = await api.get('api/books/')

    booksCount.value = Array.isArray(response.data)
      ? response.data.length
      : response.data.count
  } catch (e) {
    if (e.response?.status === 403) {
      error.value = 'У аккаунта нет прав сотрудника библиотеки'
    } else if (e.response?.status === 401) {
      error.value = 'Сессия недействительна. Войдите заново.'
    } else {
      error.value = 'Не удалось загрузить данные'
    }
  }
})
</script>

<template>
  <v-container>
    <h1 class="mb-4">Главная страница</h1>

    <p class="mb-6">
      Система управления библиотекой
    </p>

    <v-alert v-if="error" type="error">
      {{ error }}
    </v-alert>

    <v-card v-else max-width="320" class="pa-4">
      <v-icon
        icon="mdi-book-open-variant"
        size="40"
        color="primary"
      />

      <v-card-title>Книг в каталоге</v-card-title>

      <v-card-text class="text-h3">
        {{ booksCount ?? '...' }}
      </v-card-text>
    </v-card>
  </v-container>
</template>
