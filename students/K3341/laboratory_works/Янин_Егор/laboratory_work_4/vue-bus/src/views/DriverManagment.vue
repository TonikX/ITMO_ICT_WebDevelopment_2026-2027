<template>
  <div>
    <h2>Управление водителями</h2>
    
  </div>
</template>

<script>
import DriverList from '@/components/DriverList.vue';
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
        const response = await axios.get('http://localhost:8000/api/drivers/');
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