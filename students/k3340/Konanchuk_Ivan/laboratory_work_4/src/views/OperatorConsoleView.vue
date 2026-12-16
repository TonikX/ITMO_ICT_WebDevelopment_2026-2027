<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import DitherHeroArt from "@/components/DitherHeroArt.vue";
import DitherBar from "@/components/DitherBar.vue";
import DitherButton from "@/components/DitherButton.vue";
import DitherChart from "@/components/DitherChart.vue";
import StatusBadge from "@/components/StatusBadge.vue";
import StartJobDialog from "@/components/StartJobDialog.vue";
import FinishJobDialog from "@/components/FinishJobDialog.vue";
import { catalogApi } from "@/api/catalog";
import { ordersApi } from "@/api/orders";
import { reportsApi } from "@/api/reports";
import { useAuthStore } from "@/stores/auth";
import { useToastStore } from "@/stores/toast";
import {
  elapsedMinutes,
  extractApiError,
  formatDateTime,
  formatDims,
  formatMinutes,
  formatRemaining,
  jobProgressPercent,
  jobStatusLabel,
  orderStatusLabel,
  orderTotals,
} from "@/utils/format";

const auth = useAuthStore();
const toast = useToastStore();
const route = useRoute();
const router = useRouter();

const VALID_STATUSES = ["all", "new", "in_progress", "completed"];
const VALID_SCOPES = ["all", "mine", "unassigned"];

const statusTabs = [
  { id: "all", label: "Все" },
  { id: "new", label: "Новые" },
  { id: "in_progress", label: "В работе" },
  { id: "completed", label: "Готовые" },
];

const scopeTabs = [
  { id: "all", label: "Все" },
  { id: "mine", label: "Мои заказы" },
  { id: "unassigned", label: "Без исполнителя" },
];

const initialStatus = VALID_STATUSES.includes(route.query.status) ? route.query.status : "all";
const initialScope = VALID_SCOPES.includes(route.query.scope) ? route.query.scope : "all";
const initialOrder = Number(route.query.order) || null;

const allOrders = ref([]);
const searchResults = ref(null);
const printers = ref([]);
const selectedOrderId = ref(initialOrder);
const selectedOrder = ref(null);

const statusFilter = ref(initialStatus);
const scopeFilter = ref(initialScope);
const searchQuery = ref("");
const fleetCollapsed = ref(false);

const statMode = ref("printed");
const materialOrdersStats = ref([]);
const materialPrintedStats = ref([]);

const loading = ref(true);
const detailLoading = ref(false);
const loadError = ref("");
const actionBusy = ref(false);
const nowMs = ref(Date.now());

const startDialogOpen = ref(false);
const startOrderId = ref(null);
const startPrinterId = ref(null);

const finishDialogOpen = ref(false);
const finishTargetOrderId = ref(null);
const finishTargetJob = ref(null);

const searchInput = ref(null);
const detailEl = ref(null);
const queueEl = ref(null);

let pollTimer = null;
let tickTimer = null;
let searchTimer = null;
let refreshing = false;

const todayLabel = new Date().toLocaleDateString("ru-RU", {
  weekday: "long",
  day: "numeric",
  month: "long",
});

function formatMoscowIsoDate(offsetDays = 0) {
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

function pluralNewOrders(n) {
  const mod10 = n % 10;
  const mod100 = n % 100;
  if (mod10 === 1 && mod100 !== 11) return "новый заказ";
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return "новых заказа";
  return "новых заказов";
}

const busyPrintersCount = computed(() => printers.value.filter((p) => p.is_busy).length);
const freePrintersCount = computed(() => printers.value.length - busyPrintersCount.value);
const newOrdersCount = computed(() => allOrders.value.filter((o) => o.status === "new").length);

const baseOrdersList = computed(() =>
  searchQuery.value.trim() && searchResults.value !== null ? searchResults.value : allOrders.value,
);

const filteredOrders = computed(() => {
  const myId = auth.user?.id;
  return baseOrdersList.value.filter((order) => {
    if (statusFilter.value !== "all" && order.status !== statusFilter.value) return false;
    if (scopeFilter.value === "mine" && order.operator_id !== myId) return false;
    if (scopeFilter.value === "unassigned" && order.operator_id !== null) return false;
    return true;
  });
});

const myActiveOrders = computed(() => {
  const myId = auth.user?.id;
  return allOrders.value.filter(
    (order) => order.status === "in_progress" && order.operator_id === myId,
  );
});

const isMyOrder = computed(
  () =>
    Boolean(selectedOrder.value) &&
    selectedOrder.value.status === "in_progress" &&
    selectedOrder.value.operator_id === auth.user?.id,
);

const isForeignOrder = computed(
  () =>
    Boolean(selectedOrder.value) &&
    selectedOrder.value.status === "in_progress" &&
    selectedOrder.value.operator_id !== null &&
    selectedOrder.value.operator_id !== auth.user?.id,
);

const detailTotals = computed(() => orderTotals(selectedOrder.value));

const hasAvailableItems = computed(() => {
  if (!selectedOrder.value) return false;
  return (selectedOrder.value.items || []).some(
    (item) => item.quantity - (item.printed_qty || 0) - (item.in_progress_qty || 0) > 0,
  );
});

const detailJobs = computed(() => {
  if (!selectedOrder.value) return [];
  const jobs = (selectedOrder.value.items || []).flatMap((item) => item.jobs || []);
  return jobs.sort((a, b) => {
    const timeDiff = new Date(b.started_at).getTime() - new Date(a.started_at).getTime();
    return timeDiff !== 0 ? timeDiff : b.id - a.id;
  });
});

const materialChartItems = computed(() => {
  const source = statMode.value === "orders" ? materialOrdersStats.value : materialPrintedStats.value;
  return source.map((row) => ({
    id: row.id,
    label: row.name,
    value: statMode.value === "orders" ? row.orders_count : row.printed_qty,
  }));
});

function syncQuery() {
  const nextQuery = {};
  if (selectedOrderId.value) nextQuery.order = String(selectedOrderId.value);
  if (statusFilter.value !== "all") nextQuery.status = statusFilter.value;
  if (scopeFilter.value !== "all") nextQuery.scope = scopeFilter.value;

  const same =
    (route.query.order || undefined) === nextQuery.order &&
    (route.query.status || undefined) === nextQuery.status &&
    (route.query.scope || undefined) === nextQuery.scope;

  if (!same) {
    router.replace({ query: nextQuery });
  }
}

async function loadSelectedOrder(orderId, silent = false) {
  if (!orderId) {
    selectedOrder.value = null;
    return;
  }
  if (!silent) detailLoading.value = true;
  try {
    selectedOrder.value = await ordersApi.get(orderId);
  } catch (err) {
    if (err?.response?.status === 404) {
      selectedOrder.value = null;
      selectedOrderId.value = null;
    } else if (!silent) {
      toast.show(extractApiError(err, "Не удалось загрузить заказ."));
    }
  } finally {
    if (!silent) detailLoading.value = false;
  }
}

async function loadMaterialStats() {
  const start = formatMoscowIsoDate(-29);
  const end = formatMoscowIsoDate(1);
  try {
    const [byMaterial, printed] = await Promise.all([
      reportsApi.getOrdersByMaterial(start, end),
      reportsApi.getPrintedItems(start, end),
    ]);
    materialOrdersStats.value = byMaterial.materials || [];
    materialPrintedStats.value = printed.materials || [];
  } catch {
    // Не блокируем цех при временной ошибке мини-графика.
  }
}

async function fetchSearchIfNeeded() {
  const q = searchQuery.value.trim();
  if (!q) {
    searchResults.value = null;
    return;
  }
  try {
    searchResults.value = await ordersApi.list({ search: q });
  } catch {
    // Оставляем предыдущий результат при временной ошибке сети.
  }
}

async function refreshAll(silent = false) {
  if (refreshing) return;
  refreshing = true;
  if (!silent) {
    loading.value = true;
    loadError.value = "";
  }
  try {
    const [ordersData, printersData] = await Promise.all([
      ordersApi.list(),
      catalogApi.listPrinters(),
      loadMaterialStats(),
    ]);
    allOrders.value = ordersData;
    printers.value = printersData;
    if (searchQuery.value.trim()) {
      await fetchSearchIfNeeded();
    }

    const exists = ordersData.some((order) => order.id === selectedOrderId.value);
    if (!exists) {
      const preferred =
        filteredOrders.value[0] ||
        ordersData.find((order) => order.status === "in_progress") ||
        ordersData[0] ||
        null;
      selectedOrderId.value = preferred ? preferred.id : null;
    }

    if (selectedOrderId.value) {
      await loadSelectedOrder(selectedOrderId.value, silent);
    } else {
      selectedOrder.value = null;
    }
    syncQuery();
  } catch (err) {
    if (!silent) {
      loadError.value = extractApiError(err, "Не удалось загрузить данные цеха.");
    }
  } finally {
    if (!silent) loading.value = false;
    refreshing = false;
  }
}

function ensureVisibleInQueue(orderId) {
  if (filteredOrders.value.some((order) => order.id === orderId)) return;
  statusFilter.value = "all";
  scopeFilter.value = "all";
  if (searchQuery.value.trim()) {
    searchQuery.value = "";
    searchResults.value = null;
  }
}

async function selectOrder(orderId, scrollToDetail = false) {
  selectedOrderId.value = orderId;
  syncQuery();
  await loadSelectedOrder(orderId);
  if (scrollToDetail) {
    await nextTick();
    detailEl.value?.focus({ preventScroll: true });
    if (window.innerWidth <= 900 || (detailEl.value?.getBoundingClientRect().top ?? 0) < 0) {
      detailEl.value?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }
}

async function jumpToPrinterJob(activeJob) {
  if (!activeJob) return;
  ensureVisibleInQueue(activeJob.order_id);
  await selectOrder(activeJob.order_id, true);
  await nextTick();
  const btn = detailEl.value?.querySelector(`[data-end="${activeJob.id}"]`);
  if (btn) {
    btn.scrollIntoView({ block: "nearest" });
    btn.focus({ preventScroll: true });
  }
}

async function handleTakeOrder() {
  if (!selectedOrder.value || actionBusy.value) return;
  const orderId = selectedOrder.value.id;
  actionBusy.value = true;
  try {
    selectedOrder.value = await ordersApi.take(orderId);
    toast.show(`Заказ №${orderId} взят в работу`);
    ensureVisibleInQueue(orderId);
    await refreshAll(true);
  } catch (err) {
    toast.show(extractApiError(err, "Не удалось взять заказ в работу."));
    if (err?.response?.status === 409) {
      await refreshAll(true);
    }
  } finally {
    actionBusy.value = false;
  }
}

async function handleCompleteOrder() {
  if (!selectedOrder.value || actionBusy.value) return;
  const orderId = selectedOrder.value.id;
  actionBusy.value = true;
  try {
    selectedOrder.value = await ordersApi.complete(orderId);
    toast.show(`Заказ №${orderId} завершён`);
    ensureVisibleInQueue(orderId);
    await refreshAll(true);
  } catch (err) {
    toast.show(extractApiError(err, "Не удалось завершить заказ."));
    if (err?.response?.status === 409) {
      await refreshAll(true);
    }
  } finally {
    actionBusy.value = false;
  }
}

function openStartForOrder(order) {
  startOrderId.value = order.id;
  startPrinterId.value = null;
  startDialogOpen.value = true;
}

function openStartForPrinter(printer) {
  const eligible = myActiveOrders.value.filter((order) =>
    (order.items || []).some(
      (item) => item.quantity - (item.printed_qty || 0) - (item.in_progress_qty || 0) > 0,
    ),
  );
  if (!eligible.length) {
    toast.show("Для запуска печати возьмите новый заказ в работу");
    searchQuery.value = "";
    searchResults.value = null;
    statusFilter.value = "new";
    scopeFilter.value = "all";
    syncQuery();
    queueEl.value?.scrollIntoView({ behavior: "smooth", block: "start" });
    return;
  }
  const preferred = eligible.find((o) => o.id === selectedOrderId.value) || eligible[0];
  startOrderId.value = preferred.id;
  startPrinterId.value = printer.id;
  startDialogOpen.value = true;
}

function openFinishDialog(job) {
  if (!selectedOrder.value) return;
  finishTargetOrderId.value = selectedOrder.value.id;
  finishTargetJob.value = job;
  finishDialogOpen.value = true;
}

async function onJobStarted({ orderId, message }) {
  toast.show(message);
  ensureVisibleInQueue(orderId);
  selectedOrderId.value = orderId;
  await refreshAll(true);
}

async function onJobFinished({ message }) {
  toast.show(message);
  await refreshAll(true);
}

async function onDialogConflict() {
  await refreshAll(true);
}

function resetFilters() {
  searchQuery.value = "";
  searchResults.value = null;
  statusFilter.value = "all";
  scopeFilter.value = "all";
  syncQuery();
}

function onKeyDown(e) {
  if (e.key !== "/" || startDialogOpen.value || finishDialogOpen.value) return;
  const tag = document.activeElement?.tagName;
  if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
  e.preventDefault();
  searchInput.value?.focus();
}

function onVisibilityChange() {
  if (!document.hidden) {
    nowMs.value = Date.now();
    refreshAll(true);
  }
}

watch([statusFilter, scopeFilter], () => {
  syncQuery();
});

watch(searchQuery, () => {
  clearTimeout(searchTimer);
  if (!searchQuery.value.trim()) {
    searchResults.value = null;
    return;
  }
  searchTimer = setTimeout(() => {
    fetchSearchIfNeeded();
  }, 250);
});

onMounted(() => {
  refreshAll(false);
  document.addEventListener("keydown", onKeyDown);
  document.addEventListener("visibilitychange", onVisibilityChange);
  pollTimer = setInterval(() => {
    if (!document.hidden) refreshAll(true);
  }, 14000);
  tickTimer = setInterval(() => {
    nowMs.value = Date.now();
  }, 5000);
});

onBeforeUnmount(() => {
  document.removeEventListener("keydown", onKeyDown);
  document.removeEventListener("visibilitychange", onVisibilityChange);
  clearInterval(pollTimer);
  clearInterval(tickTimer);
  clearTimeout(searchTimer);
});
</script>

<template>
  <section class="hero">
    <DitherHeroArt />
    <div class="hero-copy">
      <div class="date">{{ todayLabel }}</div>
      <h1>Цех 3D-печати</h1>
      <div class="summary-strip">
        <span><b>{{ busyPrintersCount }}</b> в печати</span>
        <span><b>{{ freePrintersCount }}</b> свободно</span>
        <span><b>{{ newOrdersCount }}</b> {{ pluralNewOrders(newOrdersCount) }}</span>
      </div>
    </div>
  </section>

  <section v-if="loadError" class="state-box">
    <p class="form-error">{{ loadError }}</p>
    <div class="actions form-actions-left">
      <DitherButton variant="outline" @click="refreshAll(false)">Повторить загрузку</DitherButton>
    </div>
  </section>

  <template v-else>
    <section class="machines-band" aria-label="Принтеры">
      <div v-if="fleetCollapsed" class="line machines-collapsed">
        <span>
          <strong>Принтеры ({{ printers.length }})</strong>
          <small class="inline-meta">
            {{ busyPrintersCount }} в печати, {{ freePrintersCount }} свободно
          </small>
        </span>
        <button type="button" class="fleet-toggle" @click="fleetCollapsed = false">
          Развернуть
        </button>
      </div>

      <template v-else>
        <div v-if="printers.length" class="fleet-toolbar">
          <span class="mono">Принтеры ({{ printers.length }})</span>
          <button type="button" class="fleet-toggle" @click="fleetCollapsed = true">
            Свернуть
          </button>
        </div>

        <div v-if="loading && !printers.length" class="loading-inline">Загрузка принтеров...</div>

        <div v-else-if="!printers.length" class="state-box">
          Принтеры ещё не добавлены.
          <RouterLink to="/operator/catalog" class="inline-link">Открыть справочник →</RouterLink>
        </div>

        <div v-else class="machines-grid">
          <article v-for="printer in printers" :key="printer.id">
            <div class="line">
              <h3>{{ printer.name }}</h3>
              <StatusBadge
                :tone="printer.is_busy ? 'in_progress' : 'completed'"
                :label="printer.is_busy ? 'Печатает' : 'Свободен'"
              />
            </div>

            <template v-if="printer.active_job">
              <button
                type="button"
                class="jump"
                @click="jumpToPrinterJob(printer.active_job)"
              >
                <b>№{{ printer.active_job.order_id }}</b>
                {{ printer.active_job.part_name }} ↗
              </button>
              <div class="line progress">
                <span>{{ jobProgressPercent(printer.active_job, nowMs) }}%</span>
                <DitherBar :percent="jobProgressPercent(printer.active_job, nowMs)" />
                <span>{{ formatRemaining(printer.active_job, nowMs) }}</span>
              </div>
            </template>

            <template v-else>
              <p>
                {{ formatDims(printer) }}
                <span class="speed">до {{ printer.max_speed_mm_s }} мм/с</span>
              </p>
              <DitherButton
                variant="assign"
                icon="plus"
                :aria-label="`Назначить печать на ${printer.name}`"
                @click="openStartForPrinter(printer)"
              >
                Назначить печать
              </DitherButton>
            </template>
          </article>
        </div>
      </template>
    </section>

    <div class="work">
      <div class="left">
        <section id="queue" ref="queueEl">
          <h2>
            Очередь заказов
            <sup>{{ filteredOrders.length }}</sup>
          </h2>

          <label class="search line">
            <svg class="studio-icon" viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="10" cy="10" r="7" />
              <path d="m15 15 6 6" />
            </svg>
            <input
              ref="searchInput"
              v-model="searchQuery"
              type="search"
              aria-label="Поиск по номеру, клиенту или детали"
              placeholder="Номер, клиент или деталь"
            />
          </label>

          <div class="tab-bar queue-filters" role="group" aria-label="Фильтр по статусу">
            <button
              v-for="tab in statusTabs"
              :key="tab.id"
              type="button"
              :aria-pressed="statusFilter === tab.id"
              @click="statusFilter = tab.id"
            >
              {{ tab.label }}
            </button>
          </div>

          <div class="tab-bar scope-filters" role="group" aria-label="Фильтр по ответственному">
            <button
              v-for="tab in scopeTabs"
              :key="tab.id"
              type="button"
              :aria-pressed="scopeFilter === tab.id"
              @click="scopeFilter = tab.id"
            >
              {{ tab.label }}
            </button>
          </div>

          <div v-if="loading && !allOrders.length" class="loading-inline">Загрузка очереди...</div>

          <div v-else-if="filteredOrders.length" class="queue-rows">
            <button
              v-for="order in filteredOrders"
              :key="order.id"
              type="button"
              :aria-current="order.id === selectedOrderId ? 'true' : 'false'"
              @click="selectOrder(order.id, true)"
            >
              <span class="line">
                <strong>№{{ order.id }}</strong>
                <StatusBadge :tone="order.status" :label="orderStatusLabel(order.status)" />
              </span>
              <span class="line">
                <span>{{ order.client_full_name }}</span>
                <small>{{ orderTotals(order).printedQty }} из {{ orderTotals(order).totalQty }}</small>
              </span>
              <small
                v-if="order.operator_full_name && order.operator_id !== auth.user?.id"
                class="queue-operator"
              >
                Оператор: {{ order.operator_full_name }}
              </small>
            </button>
          </div>

          <div v-else class="state-box">
            <p>Заказов не найдено</p>
            <DitherButton variant="outline" @click="resetFilters">Сбросить фильтры</DitherButton>
          </div>
        </section>

        <section id="stats" class="stats-block">
          <h2>Материалы</h2>
          <div class="tab-bar stats-tabs">
            <button
              type="button"
              :aria-pressed="statMode === 'orders'"
              @click="statMode = 'orders'"
            >
              Заказы
            </button>
            <button
              type="button"
              :aria-pressed="statMode === 'printed'"
              @click="statMode = 'printed'"
            >
              Годные детали
            </button>
          </div>
          <DitherChart v-if="materialChartItems.length" :items="materialChartItems" />
          <p v-else>Нет данных за последние 30 дней.</p>
        </section>
      </div>

      <section id="detail" ref="detailEl" tabindex="-1" aria-label="Выбранный заказ">
        <a class="back" href="#queue">← К очереди</a>

        <div v-if="detailLoading && !selectedOrder" class="loading-inline">Загрузка карточки заказа...</div>

        <div v-else-if="!selectedOrder" class="state-box">
          <h3>Выберите заказ из очереди</h3>
          <p>Нажмите на строку слева, чтобы увидеть детали, прогресс печати и журнал запусков.</p>
        </div>

        <template v-else>
          <div class="line heading">
            <div>
              <div class="line title">
                <h2>Заказ №{{ selectedOrder.id }}</h2>
                <StatusBadge
                  :tone="selectedOrder.status"
                  :label="orderStatusLabel(selectedOrder.status)"
                />
              </div>
              <p class="customer">
                <span>{{ selectedOrder.client_full_name }}</span>
                <time>{{ formatDateTime(selectedOrder.created_at) }}</time>
                <time v-if="selectedOrder.completed_at">
                  Завершён: {{ formatDateTime(selectedOrder.completed_at) }}
                </time>
              </p>
              <p v-if="isForeignOrder" class="foreign-operator-note">
                Ответственный оператор: <b>{{ selectedOrder.operator_full_name }}</b>. Управление
                печатью и завершение доступны только ответственному оператору.
              </p>
              <p v-else-if="selectedOrder.operator_full_name" class="operator-note">
                Оператор: {{ selectedOrder.operator_full_name }}
              </p>
            </div>

            <div class="heading-action">
              <DitherButton
                v-if="selectedOrder.status === 'new'"
                variant="primary"
                :loading="actionBusy"
                @click="handleTakeOrder"
              >
                {{ actionBusy ? "Берём..." : "Взять в работу" }}
              </DitherButton>

              <DitherButton
                v-else-if="isMyOrder && detailTotals.canComplete"
                variant="primary"
                icon="check"
                :loading="actionBusy"
                @click="handleCompleteOrder"
              >
                {{ actionBusy ? "Завершение..." : "Завершить заказ" }}
              </DitherButton>

              <DitherButton
                v-else-if="isMyOrder && hasAvailableItems"
                variant="primary"
                icon="play"
                @click="openStartForOrder(selectedOrder)"
              >
                Запустить печать
              </DitherButton>
            </div>
          </div>

          <div class="line">
            <h3>Детали</h3>
            <small>Готово {{ detailTotals.printedQty }} из {{ detailTotals.totalQty }} шт.</small>
          </div>

          <div class="parts">
            <div class="part labels">
              <span>Модель</span>
              <span>Материал</span>
              <span>Слой</span>
              <span>Заполнение</span>
              <span>Готово</span>
            </div>

            <div v-for="item in selectedOrder.items" :key="item.id" class="part">
              <div>
                <strong>{{ item.part_model.name }}</strong>
                <small>
                  <span class="format">{{ item.part_model.file_format }}</span>
                  {{ formatDims(item.part_model) }}
                </small>
              </div>
              <span>{{ item.material_name }}</span>
              <span>{{ String(item.part_model.layer_height_mm).replace(".", ",") }} мм</span>
              <span>{{ item.part_model.infill_percent }}%</span>
              <div class="qty" :class="{ completed: item.printed_qty === item.quantity }">
                {{ item.printed_qty }} из {{ item.quantity }}
                <DitherBar
                  dual
                  :percent="(100 * item.printed_qty) / item.quantity"
                  :secondary-percent="(100 * (item.in_progress_qty || 0)) / item.quantity"
                />
                <small v-if="item.in_progress_qty">+ {{ item.in_progress_qty }} в печати</small>
              </div>
            </div>
          </div>

          <h3>Журнал запусков</h3>

          <div v-if="detailJobs.length" class="jobs-list">
            <div
              v-for="job in detailJobs"
              :key="job.id"
              class="line job"
              :class="{ 'job-active': job.status === 'printing' }"
            >
              <div>
                <strong>{{ job.part_name }}</strong>
                <small>
                  {{ job.printer_name }}
                  <time>
                    {{ formatDateTime(job.started_at) }}
                    <template v-if="job.finished_at">
                      - {{ formatDateTime(job.finished_at) }}
                    </template>
                    <template v-else>
                      , прошло {{ formatMinutes(elapsedMinutes(job.started_at, nowMs)) }}
                    </template>
                  </time>
                </small>
              </div>

              <template v-if="job.status === 'printing'">
                <span class="job-remaining">
                  {{ formatRemaining(job, nowMs) }}
                  <small>План {{ job.planned_qty }} шт.</small>
                </span>
                <DitherButton
                  v-if="isMyOrder"
                  variant="finish"
                  icon="check"
                  :data-end="job.id"
                  @click="openFinishDialog(job)"
                >
                  Завершить
                </DitherButton>
                <StatusBadge v-else tone="printing" label="Печатается" />
              </template>

              <template v-else>
                <span>Годных {{ job.printed_qty }} из {{ job.planned_qty }}</span>
                <StatusBadge :tone="job.status" :label="jobStatusLabel(job.status)" />
              </template>
            </div>
          </div>
          <p v-else>Печать ещё не запускали</p>
        </template>
      </section>
    </div>
  </template>

  <StartJobDialog
    v-model="startDialogOpen"
    :orders="myActiveOrders"
    :printers="printers"
    :initial-order-id="startOrderId"
    :initial-printer-id="startPrinterId"
    @started="onJobStarted"
    @conflict="onDialogConflict"
  />

  <FinishJobDialog
    v-model="finishDialogOpen"
    :order-id="finishTargetOrderId"
    :job="finishTargetJob"
    @finished="onJobFinished"
    @conflict="onDialogConflict"
  />
</template>
