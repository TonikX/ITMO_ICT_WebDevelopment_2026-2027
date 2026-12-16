<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import DitherBar from "@/components/DitherBar.vue";
import DitherButton from "@/components/DitherButton.vue";
import StatusBadge from "@/components/StatusBadge.vue";
import StudioDialog from "@/components/StudioDialog.vue";
import { ordersApi } from "@/api/orders";
import { useToastStore } from "@/stores/toast";
import {
  elapsedMinutes,
  extractApiError,
  formatDateTime,
  formatDims,
  formatMinutes,
  formatRemaining,
  jobStatusLabel,
  orderStatusLabel,
  orderTotals,
} from "@/utils/format";

const route = useRoute();
const router = useRouter();
const toast = useToastStore();

const orderId = computed(() => Number(route.params.id));

const order = ref(null);
const materials = ref([]);
const loading = ref(true);
const loadError = ref("");
const nowMs = ref(Date.now());

const deleteOpen = ref(false);
const deleting = ref(false);
const deleteError = ref("");

const inspectedModel = ref(null);
const modelDetailOpen = ref(false);

let pollTimer = null;
let tickTimer = null;

const totals = computed(() => orderTotals(order.value));

const jobs = computed(() => {
  if (!order.value) return [];
  const all = (order.value.items || []).flatMap((item) => item.jobs || []);
  return all.sort((a, b) => {
    const diff = new Date(b.started_at).getTime() - new Date(a.started_at).getTime();
    return diff !== 0 ? diff : b.id - a.id;
  });
});

const canEditOrDelete = computed(
  () => Boolean(order.value) && order.value.status === "new" && jobs.value.length === 0,
);

async function loadOrder(silent = false) {
  if (!silent) {
    loading.value = true;
    loadError.value = "";
  }
  try {
    const [orderData, materialsData] = await Promise.all([
      ordersApi.get(orderId.value),
      ordersApi.getMaterials(orderId.value),
    ]);
    order.value = orderData;
    materials.value = materialsData.materials || [];
  } catch (err) {
    if (!silent) {
      loadError.value = extractApiError(err, "Не удалось загрузить заказ.");
    }
  } finally {
    if (!silent) loading.value = false;
  }
}

function openModelSpec(partModel) {
  inspectedModel.value = partModel;
  modelDetailOpen.value = true;
}

async function confirmDelete() {
  deleteError.value = "";
  deleting.value = true;
  try {
    await ordersApi.remove(orderId.value);
    deleteOpen.value = false;
    toast.show(`Заказ №${orderId.value} удалён`);
    await router.push("/orders");
  } catch (err) {
    deleteError.value = extractApiError(err, "Не удалось удалить заказ.");
    if (err?.response?.status === 409) {
      await loadOrder(true);
    }
  } finally {
    deleting.value = false;
  }
}

function onVisibilityChange() {
  if (!document.hidden && order.value && order.value.status !== "completed") {
    nowMs.value = Date.now();
    loadOrder(true);
  }
}

onMounted(() => {
  loadOrder(false);
  document.addEventListener("visibilitychange", onVisibilityChange);
  tickTimer = setInterval(() => {
    nowMs.value = Date.now();
  }, 5000);
  pollTimer = setInterval(() => {
    if (!document.hidden && order.value && order.value.status !== "completed") {
      loadOrder(true);
    }
  }, 15000);
});

onBeforeUnmount(() => {
  document.removeEventListener("visibilitychange", onVisibilityChange);
  clearInterval(tickTimer);
  clearInterval(pollTimer);
});
</script>

<template>
  <section class="page-head">
    <RouterLink to="/orders" class="crumb-link">← Мои заказы</RouterLink>

    <div v-if="loading && !order" class="loading-inline">Загрузка карточки заказа...</div>

    <div v-else-if="loadError" class="state-box">
      <p class="form-error">{{ loadError }}</p>
      <div class="actions form-actions-left">
        <DitherButton variant="outline" @click="loadOrder(false)">Повторить</DitherButton>
        <RouterLink to="/orders" class="outline">Вернуться к заказам</RouterLink>
      </div>
    </div>

    <div v-else-if="order" class="line page-head-row">
      <div>
        <div class="line title">
          <h1>Заказ №{{ order.id }}</h1>
          <StatusBadge :tone="order.status" :label="orderStatusLabel(order.status)" />
        </div>
        <p class="customer">
          <time>Создан: {{ formatDateTime(order.created_at) }}</time>
          <time v-if="order.completed_at">Завершён: {{ formatDateTime(order.completed_at) }}</time>
          <span v-if="order.operator_full_name" class="mono">
            Оператор: {{ order.operator_full_name }}
          </span>
        </p>
      </div>

      <div v-if="canEditOrDelete" class="actions">
        <RouterLink :to="`/orders/${order.id}/edit`" class="outline">Редактировать</RouterLink>
        <DitherButton variant="danger" @click="deleteOpen = true">Удалить заказ</DitherButton>
      </div>
    </div>
  </section>

  <section v-if="order" class="page-section">
    <div class="materials-strip">
      <span class="mono">Материалы заказа:</span>
      <div class="tag-list">
        <span v-for="mat in materials" :key="mat.id" class="mono material-tag">{{ mat.name }}</span>
        <span v-if="!materials.length" class="mono">-</span>
      </div>
    </div>

    <div class="line section-subhead">
      <h2>Позиции заказа</h2>
      <small>Готово {{ totals.printedQty }} из {{ totals.totalQty }} шт.</small>
    </div>

    <div class="parts">
      <div class="part labels">
        <span>Модель</span>
        <span>Материал</span>
        <span>Слой</span>
        <span>Заполнение</span>
        <span>Готово</span>
      </div>

      <div v-for="item in order.items" :key="item.id" class="part">
        <div>
          <button type="button" class="row-title-btn" @click="openModelSpec(item.part_model)">
            <strong>{{ item.part_model.name }}</strong>
          </button>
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

    <div class="line section-subhead">
      <h2>Журнал запусков печати</h2>
      <small>{{ jobs.length ? `Запусков: ${jobs.length}` : "Ожидает старта" }}</small>
    </div>

    <div v-if="jobs.length" class="jobs-list">
      <div
        v-for="job in jobs"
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
          <StatusBadge tone="printing" label="Печатается" />
        </template>

        <template v-else>
          <span>Годных {{ job.printed_qty }} из {{ job.planned_qty }}</span>
          <StatusBadge :tone="job.status" :label="jobStatusLabel(job.status)" />
        </template>
      </div>
    </div>
    <p v-else>
      {{
        order.status === "new"
          ? "Заказ ещё не взят в работу оператором. Пока можно редактировать состав или удалить заказ."
          : "Запуски печати по этому заказу пока не начинались."
      }}
    </p>
  </section>

  <StudioDialog v-model="modelDetailOpen" :title="inspectedModel?.name || 'Параметры 3D-модели'" :max-width="520">
    <div v-if="inspectedModel" class="spec-sheet">
      <div class="spec-row">
        <span>Формат</span>
        <strong class="mono format">{{ inspectedModel.file_format }}</strong>
      </div>
      <div class="spec-row">
        <span>Файл модели</span>
        <a
          v-if="/^https?:\/\//i.test(inspectedModel.file_url)"
          :href="inspectedModel.file_url"
          target="_blank"
          rel="noopener noreferrer"
          class="mono spec-link"
        >
          {{ inspectedModel.file_url }} ↗
        </a>
        <span v-else class="mono spec-url">{{ inspectedModel.file_url }}</span>
      </div>
      <div class="spec-row">
        <span>Габариты</span>
        <span class="mono">{{ formatDims(inspectedModel) }}</span>
      </div>
      <div class="spec-row">
        <span>Толщина слоя</span>
        <span class="mono">{{ String(inspectedModel.layer_height_mm).replace(".", ",") }} мм</span>
      </div>
      <div class="spec-row">
        <span>Заполнение</span>
        <span class="mono">{{ inspectedModel.infill_percent }}%</span>
      </div>
      <div class="actions dialog-actions">
        <DitherButton variant="outline" @click="modelDetailOpen = false">Закрыть</DitherButton>
      </div>
    </div>
  </StudioDialog>

  <StudioDialog v-model="deleteOpen" :title="`Удалить заказ №${orderId}?`" :max-width="460">
    <div>
      <p>Новый заказ будет удалён без возможности восстановления. Все ваши 3D-модели останутся в каталоге.</p>
      <p v-if="deleteError" class="form-error" role="alert">{{ deleteError }}</p>
      <div class="actions dialog-actions">
        <DitherButton variant="danger" :loading="deleting" @click="confirmDelete">
          {{ deleting ? "Удаление..." : "Удалить заказ" }}
        </DitherButton>
        <DitherButton variant="outline" :disabled="deleting" @click="deleteOpen = false">
          Отмена
        </DitherButton>
      </div>
    </div>
  </StudioDialog>
</template>
