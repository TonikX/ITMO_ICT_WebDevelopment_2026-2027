<script setup>
import { ref } from 'vue'

const name = ref('Софья')
const count = ref(0)
</script>

<template>
  <h1>
    Первый компонент Vue
  </h1>
  <label>
    Имя
    <input v-model="name">
  </label>
  <p>
    Привет, {{ name }}!
  </p>
  <button @click="count++">
    Нажатий: {{ count }}
  </button>
</template>
