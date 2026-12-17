<template>
  <div class="app">
    <h1>Портал информации о воинах в онлайн-РПГ</h1>
    <button @click="fetchWarriors">Получить список воинов</button>
    <p v-if="error" role="alert">{{ error }}</p>
    <warrior-form @created="fetchWarriors" />
    <!-- Родитель передаёт массив дочернему компоненту через props. -->
    <warrior-list :warriors="warriors" />
  </div>
</template>

<script>
import WarriorForm from '@/components/WarriorForm.vue'
import WarriorList from '@/components/WarriorList.vue'
import axios from 'axios'

export default {
  components: { WarriorForm, WarriorList },
  data() { // data() возвращает реактивное состояние компонента.
    return { warriors: [], error: '' }
  },
  methods: { // methods содержит обработчики действий пользователя.
    async fetchWarriors() {
      this.error = ''
      try {
        const response = await axios.get('http://localhost:8000/warriors/list/')
        this.warriors = response.data.results
      } catch (e) {
        this.error = 'Не удалось получить список воинов. Проверьте backend и CORS.'
      }
    }
  },
  mounted() {
    // mounted вызывается после добавления компонента в DOM.
    // Запрос асинхронный: сначала отображается пустой список, затем ответ API.
    this.fetchWarriors()
  }
}
</script>
