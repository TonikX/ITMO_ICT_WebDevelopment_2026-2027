<template>
  <div>
    <h2>Управление водителями</h2>
    <button type="button" @click="logout">Выйти</button>
  </div>
</template>

<script>
import api from "@/api";

export default {
  name: 'DriverManagement',
  data() {
    return { drivers: [] };
  },
  methods: {
    logout() {
      localStorage.removeItem('access');
      localStorage.removeItem('refresh');
      this.$router.replace({ name: 'AuthView' });
    },
    async fetchDrivers() {
      try {
        const response = await api.get('/api/drivers/');
        this.drivers = response.data;
      } catch (error) {
        console.error('Ошибка при получении списка водителей:', error);
      }
    }
  },
  mounted() {
    this.fetchDrivers();
  }
};
</script>