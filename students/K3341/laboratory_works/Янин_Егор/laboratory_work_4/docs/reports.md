# Отчёты и аналитика

Реализована страница со сводным отчётом по выбранной дате и аналитическими разделами. Есть возможность посмотреть время начала и конца движения маршрутов, водителей на конкретном маршруте и количество активных водителей по классам. Каждый раздел сделан как отдельный компонент. Используются эндпоинты отчётов `/api/reports`.

Пример скрипта компонента [`DriverByClass.vue`](students\K3341\laboratory_works\Янин_Егор\laboratory_work_4\vue-bus\src\components\reports\DriversByClassReport.vue)

```js
import api from '@/api'

export default {
  name: 'DriversByClassReport',
  data() {
    return {
      driverClasses: [],
      loading: true,
      errorMessage: '',
    }
  },
  methods: {
    async fetchReport() {
      this.loading = true
      this.errorMessage = ''
      try {
        const response = await api.get('/api/reports/drivers/by-class/')
        if (!Array.isArray(response.data)) {
          throw new Error('Сервер вернул данные отчета в неожиданном формате.')
        }
        this.driverClasses = response.data
      } catch (error) {
        this.errorMessage =
          error.response?.data?.detail ||
          error.message ||
          'Не удалось загрузить отчет по классам водителей.'
      } finally {
        this.loading = false
      }
    },
  },
  mounted() {
    this.fetchReport()
  },
}
```
