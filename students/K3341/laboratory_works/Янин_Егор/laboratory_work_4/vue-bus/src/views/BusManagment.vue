<template>
  <v-container class="py-8">
  <div>
    <h2 class="text-h4">Управление автобусами</h2>
    <BusForm @saved="fetchBuses" />
    <v-divider class="my-4"></v-divider>
    <h2 class="text-h4">Список автобусов</h2>
    <BusList :buses="buses" :bus-types="busTypes" />
  </div>
  </v-container>
</template>

<script>
import { defineAsyncComponent } from 'vue';
import api from "@/api";
import BusForm from '@/components/BusForm.vue';
import BusList from '@/components/BusList.vue';

export default {
  name: 'BusManagement',
  components: {
    BusList,
    BusForm,
  },
  data() {
    return {
      buses: [],
      busTypes: [],
    };
  },
  methods: {
    logout() {
      localStorage.removeItem('access');
      localStorage.removeItem('refresh');
      this.$router.replace({ name: 'AuthView' });
    },
    async fetchBuses() {
      try {
        const response = await api.get('/api/buses/');
        this.buses = response.data;
      } catch (error) {
        console.error('Ошибка при получении списка автобусов:', error);
      }
    },
    async fetchBusTypes() {
      try {
        const response = await api.get('/api/bus-types/');
        this.busTypes = response.data;
      } catch (error) {
        console.error('Ошибка при получении типов автобусов:', error);
      }
    }
  },
  mounted() {
    this.fetchBuses();
    this.fetchBusTypes();
  }
};
</script>