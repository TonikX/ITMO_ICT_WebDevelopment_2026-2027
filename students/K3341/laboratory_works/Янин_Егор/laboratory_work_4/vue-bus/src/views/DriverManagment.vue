<template>
  <v-container class="py-8">
  <div>
    <h2 class="text-h4">Управление водителями</h2>
    <DriverForm @saved="fetchDrivers" />
    <v-divider class="my-4"></v-divider>
    <h2 class="text-h4">Список водителей</h2>
    <DriverList :drivers="drivers" :driver-classes="driverClasses" />
  </div>
  </v-container>
</template>

<script>
import { defineAsyncComponent } from 'vue';
import api from "@/api";
import DriverForm from '@/components/DriverForm.vue';

export default {
  name: 'DriverManagement',
  components: {
    DriverList: defineAsyncComponent(() => import('@/components/DriverList.vue')),
    DriverForm,
  },
  data() {
    return {
      drivers: [],
      driverClasses: [],
    };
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
    },
    async fetchDriverClasses() {
      try {
        const response = await api.get('/api/driver-classes/');
        this.driverClasses = response.data;
      } catch (error) {
        console.error('Ошибка при получении классов водителей:', error);
      }
    }
  },
  mounted() {
    this.fetchDrivers();
    this.fetchDriverClasses();
  }
};
</script>