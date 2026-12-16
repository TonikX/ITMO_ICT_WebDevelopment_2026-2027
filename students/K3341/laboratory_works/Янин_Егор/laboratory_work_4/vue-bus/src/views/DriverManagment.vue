<template>
  <div>
    <h2>Управление водителями</h2>
    
  </div>
</template>

<script>
import DriverList from '@/components/DriverList.vue';
import api from "@/api";
import axios from 'axios';

export default {
  name: 'DriverManagement',
  components: { DriverList },
  data() {
    return { drivers: [] };
  },
  methods: {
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