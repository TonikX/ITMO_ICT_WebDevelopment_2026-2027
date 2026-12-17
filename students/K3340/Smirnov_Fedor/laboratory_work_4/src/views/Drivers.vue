<template>
  <section>
    <div class="page-title">
      <h1 class="text-h5">Водители</h1>
      <v-btn v-if="!form && !loading && !error" color="primary" @click="form = {}">
        {{ showRates ? 'Добавить тариф' : 'Принять водителя' }}
      </v-btn>
    </div>
    <v-tabs v-model="showRates" color="primary" class="mb-5">
      <v-tab :value="false" @click="form = null">Водители</v-tab>
      <v-tab :value="true" @click="form = null">Тарифы</v-tab>
    </v-tabs>
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <v-progress-linear v-else-if="loading" indeterminate color="primary" aria-label="Загрузка" />
    <template v-else-if="showRates">
      <EditForm v-if="form" title="Тариф" url="/api/rates/" :id="form.pay_rate_id" :fields="form"
                @saved="load" @cancel="form = null">
        <v-col cols="12" md="4">
          <v-select v-model="form.driver_class" label="Класс" :items="classes"
                    item-title="class_number" item-value="class_number" required />
        </v-col>
        <v-col cols="12" md="4">
          <v-text-field v-model.number="form.min_years" label="Минимальный стаж, лет" type="number" min="0" required />
        </v-col>
        <v-col cols="12" md="4">
          <v-text-field v-model="form.amount" label="Оклад, ₽" type="number" min="0.01" step="0.01" required />
        </v-col>
      </EditForm>
      <v-table v-else-if="rates.length">
        <thead><tr><th>Класс</th><th>Минимальный стаж, лет</th><th>Оклад, ₽</th><th></th></tr></thead>
        <tbody>
          <tr v-for="rate in rates" :key="rate.pay_rate_id">
            <td>{{ rate.driver_class }}</td><td>{{ rate.min_years }}</td><td>{{ rate.amount }}</td>
            <td><v-btn color="primary" variant="text" @click="form = { ...rate }">Изменить</v-btn></td>
          </tr>
        </tbody>
      </v-table>
      <p v-else class="empty">Тарифов пока нет.</p>
    </template>
    <template v-else>
      <EditForm v-if="form" title="Карточка водителя" url="/api/drivers/" :id="form.employee_number"
                :fields="{ ...form, dismissed_on: form.dismissed_on || null }" @saved="load" @cancel="form = null">
        <v-col cols="12" sm="6" md="3">
          <v-text-field v-model.trim="form.last_name" label="Фамилия" required />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-text-field v-model.trim="form.first_name" label="Имя" required />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-text-field v-model.trim="form.middle_name" label="Отчество" />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-text-field v-model="form.birth_date" label="Дата рождения" type="date" required />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-text-field v-model="form.passport_series" label="Серия паспорта" inputmode="numeric" pattern="[0-9]{4}" required />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-text-field v-model="form.passport_number" label="Номер паспорта" inputmode="numeric" pattern="[0-9]{6}" required />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-text-field v-model="form.issued_on" label="Дата выдачи" type="date" required />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-text-field v-model.trim="form.issued_by" label="Кем выдан" required />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-text-field v-model="form.experience_from" label="Начало стажа" type="date" required />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-select v-model="form.driver_class" label="Класс" :items="classes"
                    item-title="class_number" item-value="class_number" required />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-select v-model="form.route" label="Основной маршрут" :items="routes"
                    :item-title="route => '№ ' + route.route_number" item-value="route_id" required />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-select v-model="form.bus" label="Закреплённый автобус" :items="buses" item-title="plate" item-value="bus_id" required />
        </v-col>
        <v-col v-if="form.employee_number" cols="12" sm="6" md="3">
          <v-text-field v-model="form.dismissed_on" label="Дата увольнения" type="date" />
        </v-col>
      </EditForm>
      <v-table v-else-if="drivers.length">
        <thead>
          <tr><th>Водитель</th><th>Класс</th><th>Стаж, лет</th><th>Оклад, ₽</th><th>Маршрут</th><th>Автобус</th><th>Увольнение</th><th></th></tr>
        </thead>
        <tbody>
          <tr v-for="driver in drivers" :key="driver.employee_number">
            <td><strong>{{ driverName(driver) }}</strong><small>Таб. № {{ driver.employee_number }}</small></td>
            <td>{{ driver.driver_class }}</td><td>{{ driver.experience_years }}</td><td>{{ driver.salary ?? 'Нет тарифа' }}</td>
            <td>№ {{ routes.find(route => route.route_id === driver.route)?.route_number }}</td>
            <td>{{ buses.find(bus => bus.bus_id === driver.bus)?.plate }}</td>
            <td>{{ driver.dismissed_on || '—' }}</td>
            <td><v-btn color="primary" variant="text" @click="form = { ...driver }">Изменить</v-btn></td>
          </tr>
        </tbody>
      </v-table>
      <p v-else class="empty">Водителей пока нет.</p>
    </template>
  </section>
</template>

<script>
import EditForm from '@/components/EditForm.vue'
import { api, errorMessage } from '@/api'
import { driverName } from '@/format'

export default {
  components: { EditForm },
  data() {
    return {
      drivers: [], classes: [], rates: [], buses: [], routes: [],
      showRates: false, form: null, loading: false, error: ''
    }
  },
  mounted() {
    this.load()
  },
  methods: {
    driverName,
    async load() {
      this.form = null
      this.error = ''
      this.loading = true
      try {
        this.classes = (await api.get('/api/classes/')).data
        this.rates = (await api.get('/api/rates/')).data
        this.routes = (await api.get('/api/routes/')).data
        this.buses = (await api.get('/api/buses/')).data
        this.drivers = (await api.get('/api/drivers/')).data
      } catch (error) {
        this.error = errorMessage(error)
      } finally {
        this.loading = false
      }
    }
  }
}
</script>
