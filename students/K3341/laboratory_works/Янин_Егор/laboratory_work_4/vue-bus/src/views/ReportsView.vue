<template>
  <v-container class="py-8">
    <h1 class="text-h4 mb-4">Отчеты</h1>
    <v-tabs v-model="activeReport" class="mb-4">
      <v-tab value="company-status">Сводный отчет</v-tab>
      <v-tab value="movement">Движение маршрутов</v-tab>
      <v-tab value="route-drivers">Водители по маршруту</v-tab>
      <v-tab value="driver-classes">Водители по классам</v-tab>
      <v-tab value="fleet">Автопарк по типам</v-tab>
    </v-tabs>

    <component :is="activeReportComponent" />
  </v-container>
</template>

<script>
import DriversByClassReport from '@/components/reports/DriversByClassReport.vue'
import CompanyStatusReport from '@/components/reports/CompanyStatusReport.vue'
import FleetByBusTypeReport from '@/components/reports/FleetByBusTypeReport.vue'
import RouteDriversReport from '@/components/reports/RouteDriversReport.vue'
import RouteMovementReport from '@/components/reports/RouteMovementReport.vue'

export default {
  name: 'ReportsView',
  components: {
    DriversByClassReport,
    CompanyStatusReport,
    FleetByBusTypeReport,
    RouteDriversReport,
    RouteMovementReport,
  },
  data() {
    return {
      activeReport: 'company-status',
    }
  },
  computed: {
    activeReportComponent() {
      return {
        'company-status': CompanyStatusReport,
        movement: RouteMovementReport,
        'route-drivers': RouteDriversReport,
        'driver-classes': DriversByClassReport,
        fleet: FleetByBusTypeReport,
      }[this.activeReport]
    },
  },
}
</script>
