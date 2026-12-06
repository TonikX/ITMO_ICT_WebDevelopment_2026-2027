<template>
  <form @submit.prevent="createWarrior">
    <h2>Создание воина</h2>

    <input
        v-model="warrior.name"
        type="text"
        placeholder="Имя"
        required>

    <input
        v-model="warrior.race"
        type="text"
        placeholder="Раса"
        required>

    <button type="submit">Создать</button>
  </form>
</template>

<script>
import axios from "axios";

export default {
  name: "WarriorForm",

  data() {
    return {
      warrior: {
        name: '',
        race: ''
      }
    }
  },

  methods: {
    async createWarrior() {
      try {
        await axios.post(
          'http://62.109.28.95:8890/warrior/create1',
          this.warrior
        );
        alert('Воин успешно создан');
      } catch (e) {
          console.error(e);
          alert('Ошибка: ' + e.message);
        }
    }
  }
}
</script>

<style scoped>
form {
  margin: 20px 0;
}

input {
  padding: 10px;
  margin-right: 10px;
}
</style>