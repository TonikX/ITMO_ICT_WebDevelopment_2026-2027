<template>
  <div class="hello">
    <h1>{{ title }}</h1>
    <p>Первый компонент на Vue.js. Нажатий: {{ count }}</p>
    <button @click="count++">Нажми меня</button>
  </div>
</template>

<script>
export default {
  name: 'Hello',
  data() {
    return {
      title: 'Привет, Vue!',
      count: 0,
    }
  },
}
</script>

<style scoped>
.hello {
  padding: 24px;
}
button {
  padding: 6px 14px;
  cursor: pointer;
}
</style>
