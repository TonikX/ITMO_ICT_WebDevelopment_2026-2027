<script setup>
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import DitherBar from "@/components/DitherBar.vue";
import DitherButton from "@/components/DitherButton.vue";
import DitherHeroArt from "@/components/DitherHeroArt.vue";
import StatusBadge from "@/components/StatusBadge.vue";
import { ordersApi } from "@/api/orders";
import {
  extractApiError,
  formatDateTime,
  orderStatusLabel,
  orderTotals,
} from "@/utils/format";

const router = useRouter();

const statusTabs = [
  { id: "all", label: "Все" },
  { id: "new", label: "Новые" },
  { id: "in_progress", label: "В работе" },
  { id: "completed", label: "Завершённые" },
];

const orders = ref([]);
const loading = ref(true);
const loadError = ref("");
const statusFilter = ref("all");
const searchQuery = ref("");

const counts = computed(() => ({
  total: orders.value.length,
  inProgress: orders.value.filter((o) => o.status === "in_progress").length,
  completed: orders.value.filter((o) => o.status === "completed").length,
}));

const filteredOrders = computed(() => {
  const q = searchQuery.value.trim().replace(/^№\s*/, "").toLowerCase();
  return orders.value.filter((order) => {
    if (statusFilter.value !== "all" && order.status !== statusFilter.value) return false;
    if (q) {
      const partsText = (order.items || []).map((item) => item.part_model.name).join(" ");
      const hay = `${order.id} ${partsText}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
});

function uniqueMaterials(order) {
  return [...new Set((order.items || []).map((item) => item.material_name))];
}

function itemsPreview(order) {
  const names = (order.items || []).map((item) => item.part_model.name);
  if (names.length <= 2) return names.join(", ");
  return `${names.slice(0, 2).join(", ")} и ещё ${names.length - 2}`;
}

async function loadOrders() {
  loading.value = true;
  loadError.value = "";
  try {
    orders.value = await ordersApi.list();
  } catch (err) {
    loadError.value = extractApiError(err, "Не удалось загрузить список заказов.");
  } finally {
    loading.value = false;
  }
}

function resetFilters() {
  statusFilter.value = "all";
  searchQuery.value = "";
}

onMounted(loadOrders);
</script>

<template>
  <section class="hero client-hero">
    <DitherHeroArt />
    <div class="hero-copy">
      <div class="date">Личный кабинет клиента</div>
      <h1>Мои заказы</h1>
      <div class="summary-strip">
        <span><b>{{ counts.total }}</b> всего</span>
        <span><b>{{ counts.inProgress }}</b> в работе</span>
        <span><b>{{ counts.completed }}</b> завершено</span>
      </div>
      <div class="hero-cta">
        <DitherButton variant="primary" icon="plus" @click="router.push('/orders/new')">
          Новый заказ
        </DitherButton>
      </div>
    </div>
  </section>

  <section class="page-section">
    <div class="toolbar-row">
      <label class="search line toolbar-search">
        <svg class="studio-icon" viewBox="0 0 24 24" aria-hidden="true">
          <circle cx="10" cy="10" r="7" />
          <path d="m15 15 6 6" />
        </svg>
        <input
          v-model="searchQuery"
          type="search"
          aria-label="Поиск по номеру заказа или детали"
          placeholder="Номер заказа или название детали"
        />
      </label>

      <div class="tab-bar" role="group" aria-label="Фильтр по статусу">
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
    </div>

    <div v-if="loading" class="loading-inline">Загрузка заказов...</div>

    <div v-else-if="loadError" class="state-box">
      <p class="form-error">{{ loadError }}</p>
      <DitherButton variant="outline" @click="loadOrders">Повторить</DitherButton>
    </div>

    <div v-else-if="!orders.length" class="state-box empty-onboarding">
      <h3>У вас пока нет заказов на 3D-печать</h3>
      <p>
        Оформите первый заказ: добавить 3D-модель с габаритами и параметрами печати можно прямо на
        странице оформления или заранее в разделе «3D-модели».
      </p>
      <div class="actions form-actions-left">
        <DitherButton variant="primary" icon="plus" @click="router.push('/orders/new')">
          Оформить первый заказ
        </DitherButton>
        <RouterLink to="/models" class="outline">Открыть 3D-модели</RouterLink>
      </div>
    </div>

    <div v-else-if="!filteredOrders.length" class="state-box">
      <p>По выбранному фильтру заказы не найдены.</p>
      <DitherButton variant="outline" @click="resetFilters">Сбросить фильтры</DitherButton>
    </div>

    <div v-else class="data-table">
      <div class="table-row table-head client-orders-grid">
        <span>Заказ</span>
        <span>Детали и материалы</span>
        <span>Статус</span>
        <span>Готовность</span>
      </div>

      <RouterLink
        v-for="order in filteredOrders"
        :key="order.id"
        :to="`/orders/${order.id}`"
        class="table-row table-row-link client-orders-grid"
      >
        <div>
          <strong>Заказ №{{ order.id }}</strong>
          <small>{{ formatDateTime(order.created_at) }}</small>
        </div>

        <div data-label="Детали">
          <strong class="order-items-title">{{ itemsPreview(order) }}</strong>
          <small>{{ uniqueMaterials(order).join(", ") }}</small>
        </div>

        <div data-label="Статус">
          <StatusBadge :tone="order.status" :label="orderStatusLabel(order.status)" />
          <small v-if="order.completed_at">{{ formatDateTime(order.completed_at) }}</small>
        </div>

        <div
          class="qty"
          :class="{
            completed:
              orderTotals(order).totalQty > 0 &&
              orderTotals(order).printedQty === orderTotals(order).totalQty,
          }"
          data-label="Готовность"
        >
          {{ orderTotals(order).printedQty }} из {{ orderTotals(order).totalQty }} шт.
          <DitherBar
            dual
            :percent="
              orderTotals(order).totalQty
                ? (100 * orderTotals(order).printedQty) / orderTotals(order).totalQty
                : 0
            "
            :secondary-percent="
              orderTotals(order).totalQty
                ? (100 * orderTotals(order).inProgressQty) / orderTotals(order).totalQty
                : 0
            "
          />
          <small v-if="orderTotals(order).inProgressQty">
            + {{ orderTotals(order).inProgressQty }} в печати
          </small>
        </div>
      </RouterLink>
    </div>
  </section>
</template>
