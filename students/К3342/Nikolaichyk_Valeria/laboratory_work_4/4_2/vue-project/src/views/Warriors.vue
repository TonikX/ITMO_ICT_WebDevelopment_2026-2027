<template>
  <div class="app">
    <h1>Портал информации о воинах в онлайн РПГ</h1>

    <button @click="fetchWarriors">
      Получить список воинов
    </button>

    <warrior-form/>
    <warrior-list :warriors="warriors"/>
  </div>
</template>

<script>
import WarriorForm from "@/components/WarriorForm.vue";
import WarriorList from "@/components/WarriorList.vue";
import axios from "axios";

export default {
  components: {
    WarriorForm,
    WarriorList
  },

  data() {
    return {
      warriors: []
    }
  },

  methods: {
    async fetchWarriors() {
      try {
        const response = await axios.get(
          'http://62.109.28.95:8890/warriors/list/'
        );
        this.warriors = response.data.results;
      } catch (e) {
        alert('Ошибка получения данных');
      }
    }
  },

  mounted() {
    this.fetchWarriors();
  }
}
</script>