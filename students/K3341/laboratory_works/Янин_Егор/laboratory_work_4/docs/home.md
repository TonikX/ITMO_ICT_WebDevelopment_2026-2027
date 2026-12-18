# Главная страница

На главной странице отображается количество активных автобусов, водителей и действующих марщрутов. Есть кнопка обновления данных на странице. В шапке сайта находится навигация по разделам и кнопка выхода из аккаунта. Страница собрана из компонентов `Vuetify`.

```js
methods: {
    async fetchStats() {
      this.loading = true
      this.error = null

      try {
        const [busesResponse, driversResponse, routesResponse] = await Promise.all([
          api.get('/api/buses/'),
          api.get('/api/drivers/'),
          api.get('/api/routes/'),
        ])

        const lists = [
          busesResponse.data,
          driversResponse.data,
          routesResponse.data,
        ]
        if (!lists.every(Array.isArray)) {
          throw new Error('Сервер вернул данные в неожиданном формате.')
        }

        this.stats = {
          activeBuses: busesResponse.data.length,
          activeDrivers: driversResponse.data.length,
          activeRoutes: routesResponse.data.length,
        }
      } catch (error) {
        this.error =
          error.response?.data?.detail ||
          error.message ||
          'Не удалось загрузить данные автопарка.'
      } finally {
        this.loading = false
      }
    },
  },
  mounted() {
    this.fetchStats()
  }
```
