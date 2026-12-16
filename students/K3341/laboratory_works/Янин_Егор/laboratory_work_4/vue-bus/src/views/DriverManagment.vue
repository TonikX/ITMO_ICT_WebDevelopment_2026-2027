<template>
  <div>
    <h2>Управление водителями</h2>
    <DriverList :drivers="drivers" />
  </div>
</template>

<script>
import { defineAsyncComponent } from 'vue';
import api from "@/api";

export default {
  name: 'DriverManagement',
  components: {
    DriverList: defineAsyncComponent(() => import('@/components/DriverList.vue'))
  },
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