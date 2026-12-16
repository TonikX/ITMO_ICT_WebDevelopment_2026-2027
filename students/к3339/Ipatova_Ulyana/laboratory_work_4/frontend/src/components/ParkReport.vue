<script setup>
import { VExpansionPanel, VExpansionPanels, VExpansionPanelText, VExpansionPanelTitle } from 'vuetify/components'

defineProps({
  busTypes: { type: Array, required: true },
})

const busHeaders = [
  { title: 'Госномер', key: 'registration_number' },
]
const driverHeaders = [
  { title: 'ФИО', key: 'full_name' },
  { title: 'Класс', key: 'driver_class' },
  { title: 'Общий стаж, мес.', key: 'total_experience_months', align: 'end' },
]
</script>

<template>
  <section aria-labelledby="park-report-title">
    <h2 id="park-report-title" class="text-h6 mb-4">Сводный отчёт по автопарку</h2>

    <v-card v-if="busTypes.length === 0" color="surface" class="pa-4">Типы автобусов не найдены.</v-card>
    <v-card v-else color="surface">
      <VExpansionPanels variant="accordion" flat static class="report-panels">
        <VExpansionPanel v-for="busType in busTypes" :key="busType.bus_type_id">
          <VExpansionPanelTitle class="px-4 py-3">
            <div class="d-flex align-center flex-wrap ga-2 mr-2">
              <strong class="text-break">{{ busType.type_name }}</strong>
              <span class="text-body-2 text-muted">Автобусов {{ busType.bus_count }}</span>
              <span class="text-body-2 text-muted">Водителей {{ busType.driver_count }}</span>
              <span class="text-body-2 text-muted">Маршрутов {{ busType.route_count }}</span>
            </div>
          </VExpansionPanelTitle>
          <VExpansionPanelText>
            <dl class="report-facts mb-4">
              <div>
                <dt>Вместимость, чел.</dt>
                <dd>{{ busType.capacity }}</dd>
              </div>
              <div>
                <dt>Суммарная длительность маршрутов, мин</dt>
                <dd>{{ busType.total_duration_minutes }}</dd>
              </div>
              <div>
                <dt>Средний возраст водителей, лет</dt>
                <dd>{{ busType.average_driver_age_years?.toLocaleString('ru-RU') ?? 'Нет данных' }}</dd>
              </div>
              <div>
                <dt>Средний стаж водителей, мес.</dt>
                <dd>{{ busType.average_driver_experience_months?.toLocaleString('ru-RU') ?? 'Нет данных' }}</dd>
              </div>
            </dl>

            <p v-if="busType.routes.length === 0">Нет обслуживаемых маршрутов.</p>
            <VExpansionPanels v-else variant="accordion" flat static class="route-panels">
              <VExpansionPanel v-for="route in busType.routes" :key="route.route_id">
                <VExpansionPanelTitle class="px-4 py-3">
                  <span class="text-body-2 text-break mr-2">
                    <strong>Маршрут №{{ route.route_number }}</strong> · {{ route.start_point }} - {{ route.end_point }}
                  </span>
                </VExpansionPanelTitle>
                <VExpansionPanelText>
                  <dl class="report-facts mb-4">
                    <div>
                      <dt>Начало движения</dt>
                      <dd>{{ route.service_start_time.slice(0, 5) }}</dd>
                    </div>
                    <div>
                      <dt>Окончание движения</dt>
                      <dd>{{ route.service_end_time.slice(0, 5) }}</dd>
                    </div>
                    <div>
                      <dt>Интервал, мин</dt>
                      <dd>{{ route.interval_minutes }}</dd>
                    </div>
                    <div>
                      <dt>Длительность, мин</dt>
                      <dd>{{ route.duration_minutes }}</dd>
                    </div>
                    <div>
                      <dt>Активность</dt>
                      <dd>
                        <v-chip :color="route.is_active ? 'success' : 'muted'" size="small" variant="tonal">
                          {{ route.is_active ? 'Активен' : 'Неактивен' }}
                        </v-chip>
                      </dd>
                    </div>
                  </dl>

                  <div class="participants-tables">
                    <v-card color="surface">
                      <h3 class="text-subtitle-1 font-weight-bold px-4 pt-3">Автобусы маршрута</h3>
                      <v-data-table
                        :headers="busHeaders"
                        :items="route.buses"
                        :items-per-page="-1"
                        item-value="bus_id"
                        density="compact"
                        disable-sort
                        hide-default-footer
                        no-data-text="Нет обслуживающих автобусов."
                      />
                    </v-card>
                    <v-card color="surface">
                      <h3 class="text-subtitle-1 font-weight-bold px-4 pt-3">Водители маршрута</h3>
                      <v-data-table
                        :headers="driverHeaders"
                        :items="route.drivers"
                        :items-per-page="-1"
                        item-value="driver_id"
                        density="compact"
                        disable-sort
                        hide-default-footer
                        no-data-text="Нет обслуживающих водителей."
                      />
                    </v-card>
                  </div>
                </VExpansionPanelText>
              </VExpansionPanel>
            </VExpansionPanels>
          </VExpansionPanelText>
        </VExpansionPanel>
      </VExpansionPanels>
    </v-card>
  </section>
</template>

<style scoped>
.route-panels {
  border: 1px solid rgb(var(--v-theme-outline));
  border-radius: 8px;
}

.report-panels :deep(*) {
  transition: none !important;
}

.report-facts,
.participants-tables {
  display: grid;
  gap: 12px 16px;
}

.report-facts {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.report-facts dt {
  color: rgb(var(--v-theme-muted));
  font-size: 0.875rem;
}

.participants-tables {
  grid-template-columns: minmax(0, 1fr) minmax(0, 2fr);
  align-items: start;
}

@media (max-width: 950px) {
  .report-facts {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .participants-tables {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 599px) {
  .report-facts {
    grid-template-columns: 1fr;
  }
}
</style>
