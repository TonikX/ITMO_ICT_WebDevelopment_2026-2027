# Управление данными

Для просмотра, фильтрации, изменения и удаления данных реализованы соответствующие разделы. В каждом есть форма для создания новой сущности, список всех активных с фильтрацией. При нажатии на отдельную запись в списке открывается детализированное представление. В нём можно посмотреть подробные данные, изменить их и удалить её.

Страница состоит из компонентов формы и списка, компонент формы используется в общем разделе для создания и в детализированном для удаления.

Пример скрипт части в [`DriverManagement.vue`](students\K3341\laboratory_works\Янин_Егор\laboratory_work_4\vue-bus\src\views\DriverManagment.vue)

```js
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
```
