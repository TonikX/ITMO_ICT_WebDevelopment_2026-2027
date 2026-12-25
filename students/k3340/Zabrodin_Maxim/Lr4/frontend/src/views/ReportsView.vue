<template>
  <div>
    <h1 class="mb-4">Отчёты</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="pa-4 mb-6">
      <h2 class="mb-4">Отчётный период</h2>

      <v-row>
        <v-col>
          <v-text-field
            v-model="dateFrom"
            label="Дата с"
            type="date"
          />
        </v-col>

        <v-col>
          <v-text-field
            v-model="dateTo"
            label="Дата по"
            type="date"
          />
        </v-col>
      </v-row>

      <v-btn color="primary" @click="loadReports">
        Сформировать отчёты
      </v-btn>

      <v-btn variant="text" @click="resetFilters">
        Сбросить
      </v-btn>
    </v-card>

    <v-card class="pa-4 mb-6">
      <h2 class="mb-4">Выполненные работы</h2>

      <v-table>
        <thead>
          <tr>
            <th>Заявка</th>
            <th>Дата оплаты</th>
            <th>Заказчик</th>
            <th>Код услуги</th>
            <th>Исполнитель</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="work in completedWorks" :key="work.id">
            <td>№{{ work.application_id }}</td>
            <td>{{ work.paid_on }}</td>
            <td>{{ work.client_name }}</td>
            <td>{{ work.service_code }}</td>
            <td>{{ work.employee_last_name }}</td>
          </tr>
        </tbody>
      </v-table>

      <p v-if="!completedWorks.length" class="mt-4">
        Выполненные работы за этот период не найдены
      </p>
    </v-card>

    <v-card class="pa-4 mb-6">
      <h2 class="mb-4">Количество выполненных заявок по сотрудникам</h2>

      <v-table>
        <thead>
          <tr>
            <th>Имя</th>
            <th>Фамилия</th>
            <th>Выполнено заявок</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="employee in employeeApplications" :key="employee.id">
            <td>{{ employee.first_name }}</td>
            <td>{{ employee.last_name }}</td>
            <td>{{ employee.application_count }}</td>
          </tr>
        </tbody>
      </v-table>

      <p v-if="!employeeApplications.length" class="mt-4">
        Нет данных
      </p>
    </v-card>

    <v-card class="pa-4">
      <h2 class="mb-4">Объём и стоимость работ за предыдущий квартал</h2>

      <p class="mb-4">
        Период: {{ quarterlyReport.date_from }}
        — {{ quarterlyReport.date_to }}
      </p>

      <v-table>
        <thead>
          <tr>
            <th>Исполнитель</th>
            <th>Код услуги</th>
            <th>Услуга</th>
            <th>Объём работ</th>
            <th>Стоимость, руб.</th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="row in quarterlyReport.rows"
            :key="`${row.employee_id}-${row.service_id}`"
          >
            <td>
              {{ row.employee__first_name }}
              {{ row.employee__last_name }}
            </td>

            <td>{{ row.service__code }}</td>
            <td>{{ row.service__name }}</td>

            <td>
              {{ row.quantity_total }} {{ row.service__unit }}
            </td>

            <td>{{ row.cost_total }}</td>
          </tr>
        </tbody>
      </v-table>

      <p v-if="!quarterlyReport.rows.length" class="mt-4">
        За предыдущий квартал выполненных работ нет
      </p>
    </v-card>
  </div>
</template>

<script>
import api from '@/api'

export default {
  data() {
    return {
      dateFrom: '',
      dateTo: '',
      completedWorks: [],
      employeeApplications: [],
      quarterlyReport: {
        date_from: '',
        date_to: '',
        rows: []
      },
      error: ''
    }
  },

  methods: {
    async loadReports() {
      const params = {}

      if (this.dateFrom) {
        params.date_from = this.dateFrom
      }

      if (this.dateTo) {
        params.date_to = this.dateTo
      }

      try {
        this.error = ''

        const worksResponse = await api.get(
          'reports/completed-works/',
          { params }
        )

        this.completedWorks = worksResponse.data

        const employeesResponse = await api.get(
          'reports/employee-applications/',
          { params }
        )

        this.employeeApplications = employeesResponse.data

        const quarterResponse = await api.get(
          'reports/quarterly-work/'
        )

        this.quarterlyReport = quarterResponse.data

      } catch (error) {
        this.error = 'Не удалось сформировать отчёты'
      }
    },

    resetFilters() {
      this.dateFrom = ''
      this.dateTo = ''
      this.loadReports()
    }
  },

  mounted() {
    this.loadReports()
  }
}
</script>