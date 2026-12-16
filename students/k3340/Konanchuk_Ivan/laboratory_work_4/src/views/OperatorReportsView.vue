<script setup>
import { computed, onMounted, ref } from "vue";
import DitherButton from "@/components/DitherButton.vue";
import DitherChart from "@/components/DitherChart.vue";
import DitherPieChart from "@/components/DitherPieChart.vue";
import StudioDatePicker from "@/components/StudioDatePicker.vue";
import { reportsApi } from "@/api/reports";
import { extractApiError, formatDateTime, orderStatusLabel } from "@/utils/format";

function moscowIsoDate(offsetDays = 0) {
  const date = new Date(Date.now() + offsetDays * 86400000);
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Europe/Moscow",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(date);
  const map = Object.fromEntries(parts.map((p) => [p.type, p.value]));
  return `${map.year}-${map.month}-${map.day}`;
}

function moscowMonthStart() {
  const today = moscowIsoDate(0);
  return `${today.slice(0, 8)}01`;
}

const STATUS_COLORS = {
  new: "--steel",
  in_progress: "--red",
  completed: "--sage",
};

const start = ref(moscowIsoDate(-29));
const end = ref(moscowIsoDate(1));
const activePreset = ref("30d");

const loading = ref(true);
const error = ref("");
const data = ref(null);

const presets = [
  { id: "7d", label: "7 дней" },
  { id: "30d", label: "30 дней" },
  { id: "month", label: "Этот месяц" },
];

const totalOrders = computed(() => data.value?.byStatus?.total ?? 0);

const statusPieItems = computed(() =>
  (data.value?.byStatus?.statuses || []).map((row) => ({
    id: row.status,
    label: orderStatusLabel(row.status),
    value: row.count,
    colorVar: STATUS_COLORS[row.status] || "--muted",
  })),
);

const ordersByMaterialPie = computed(() =>
  (data.value?.byMaterial?.materials || []).map((row) => ({
    id: row.id,
    label: row.name,
    value: row.orders_count,
  })),
);

const printedItemsChart = computed(() =>
  (data.value?.printedItems?.materials || []).map((row) => ({
    id: row.id,
    label: row.name,
    value: row.printed_qty,
  })),
);

const totalPrintedQty = computed(() =>
  (data.value?.printedItems?.materials || []).reduce((sum, row) => sum + (row.printed_qty || 0), 0),
);

const avgHoursFormatted = computed(() => {
  const hours = data.value?.avgCompletion?.avg_completion_hours;
  if (hours === null || hours === undefined) return "-";
  return `${Number(hours).toFixed(2).replace(".", ",")} ч`;
});

function applyPreset(presetId) {
  activePreset.value = presetId;
  if (presetId === "7d") {
    start.value = moscowIsoDate(-6);
    end.value = moscowIsoDate(1);
  } else if (presetId === "30d") {
    start.value = moscowIsoDate(-29);
    end.value = moscowIsoDate(1);
  } else if (presetId === "month") {
    start.value = moscowMonthStart();
    end.value = moscowIsoDate(1);
  }
  loadReports();
}

function onCustomDateChange(field, value) {
  activePreset.value = "custom";
  if (field === "start") start.value = value;
  else end.value = value;
}

async function loadReports() {
  error.value = "";
  if (!start.value || !end.value) {
    error.value = "Укажите начало и конец периода.";
    return;
  }
  if (start.value >= end.value) {
    error.value = "Конец периода должен быть позже начала (полуинтервал [start, end)).";
    return;
  }
  loading.value = true;
  try {
    data.value = await reportsApi.getAll(start.value, end.value);
  } catch (err) {
    error.value = extractApiError(err, "Не удалось сформировать отчёты.");
  } finally {
    loading.value = false;
  }
}

onMounted(loadReports);
</script>

<template>
  <section class="page-head">
    <div class="date">Аналитика по московскому времени [start, end)</div>
    <h1>Отчёты за период</h1>
    <p>Четыре отчёта по заказам, материалам, напечатанным деталям и среднему времени выполнения.</p>
  </section>

  <section class="page-section">
    <form class="studio-form report-controls" novalidate @submit.prevent="loadReports">
      <div class="tab-bar preset-tabs" role="group" aria-label="Быстрые периоды">
        <button
          v-for="preset in presets"
          :key="preset.id"
          type="button"
          :aria-pressed="activePreset === preset.id"
          @click="applyPreset(preset.id)"
        >
          {{ preset.label }}
        </button>
      </div>

      <div class="report-date-row">
        <StudioDatePicker
          :model-value="start"
          label="Начало периода (включительно)"
          @update:model-value="onCustomDateChange('start', $event)"
        />
        <StudioDatePicker
          :model-value="end"
          label="Конец периода (не включая)"
          @update:model-value="onCustomDateChange('end', $event)"
        />
        <DitherButton type="submit" variant="primary" icon="play" :loading="loading">
          {{ loading ? "Расчёт..." : "Построить отчёт" }}
        </DitherButton>
      </div>

      <p v-if="error" class="form-error" role="alert">{{ error }}</p>
      <small v-else-if="data?.byStatus?.period" class="report-period-note">
        Интервал сервера (МСК): {{ formatDateTime(data.byStatus.period.start) }} -
        {{ formatDateTime(data.byStatus.period.end) }}
      </small>
    </form>

    <div v-if="loading && !data" class="loading-inline">Формирование отчётов...</div>

    <div v-else-if="data" class="reports-grid">
      <!-- 1. Orders by status -->
      <section class="report-panel">
        <div class="line">
          <h2>Заказы по статусам</h2>
          <span class="mono">Всего: {{ totalOrders }}</span>
        </div>
        <p>Распределение заказов, созданных в выбранном интервале.</p>
        <DitherPieChart :items="statusPieItems" center-label="заказов" />
      </section>

      <!-- 2. Average completion time -->
      <section class="report-panel">
        <h2>Среднее время выполнения</h2>
        <p>Средняя длительность от создания до завершения по заказам, завершённым в периоде.</p>

        <div class="big-kpi">
          <div class="big-kpi-value mono">{{ avgHoursFormatted }}</div>
          <small>
            Завершённых заказов в выборке:
            <b>{{ data.avgCompletion.completed_orders_count }}</b>
          </small>
        </div>

        <p v-if="data.avgCompletion.completed_orders_count === 0" class="muted-note">
          За выбранный период нет завершённых заказов, попробуйте расширить интервал дат.
        </p>
      </section>

      <!-- 3. Orders by material (no double counting) -->
      <section class="report-panel">
        <h2>Заказы по материалам</h2>
        <p>Число уникальных заказов с каждым материалом (без двойного учёта, если материал повторяется в позициях).</p>
        <DitherPieChart
          v-if="ordersByMaterialPie.length"
          :items="ordersByMaterialPie"
          center-label="упоминаний"
        />
        <p v-else>Материалы не найдены.</p>
      </section>

      <!-- 4. Printed good items of completed orders -->
      <section class="report-panel">
        <div class="line">
          <h2>Напечатанные годные детали</h2>
          <span class="mono">Итого: {{ totalPrintedQty }} шт.</span>
        </div>
        <p>Сумма годных деталей по завершённым в периоде заказам в разрезе материалов.</p>
        <DitherChart v-if="printedItemsChart.length" :items="printedItemsChart" />
        <p v-else>Материалы не найдены.</p>
      </section>
    </div>
  </section>
</template>
