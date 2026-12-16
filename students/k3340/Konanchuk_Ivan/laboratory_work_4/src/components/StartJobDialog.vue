<script setup>
import { computed, ref, watch } from "vue";
import StudioDialog from "@/components/StudioDialog.vue";
import DitherButton from "@/components/DitherButton.vue";
import { ordersApi } from "@/api/orders";
import { extractApiError, fitsPrinter, formatDims, formatMinutes } from "@/utils/format";

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false,
  },
  orders: {
    type: Array,
    default: () => [],
  },
  printers: {
    type: Array,
    default: () => [],
  },
  initialOrderId: {
    type: Number,
    default: null,
  },
  initialPrinterId: {
    type: Number,
    default: null,
  },
});

const emit = defineEmits(["update:modelValue", "started", "conflict"]);

const selectedOrderId = ref(null);
const selectedItemId = ref(null);
const selectedPrinterId = ref(null);
const plannedQty = ref(1);
const estimatedMin = ref(180);
const error = ref("");
const submitting = ref(false);

function itemRemaining(item) {
  if (!item) return 0;
  return Math.max(0, item.quantity - (item.printed_qty || 0) - (item.in_progress_qty || 0));
}

const eligibleOrders = computed(() =>
  props.orders.filter((order) => (order.items || []).some((item) => itemRemaining(item) > 0)),
);

const freePrinters = computed(() => props.printers.filter((printer) => !printer.is_busy));

const fixedPrinter = computed(() =>
  props.initialPrinterId
    ? freePrinters.value.find((printer) => printer.id === props.initialPrinterId) || null
    : null,
);

const currentOrder = computed(
  () => eligibleOrders.value.find((order) => order.id === selectedOrderId.value) || eligibleOrders.value[0] || null,
);

const availableItems = computed(() =>
  (currentOrder.value?.items || []).filter((item) => itemRemaining(item) > 0),
);

const currentItem = computed(
  () => availableItems.value.find((item) => item.id === selectedItemId.value) || availableItems.value[0] || null,
);

const currentPrinter = computed(
  () =>
    fixedPrinter.value ||
    freePrinters.value.find((printer) => printer.id === selectedPrinterId.value) ||
    freePrinters.value[0] ||
    null,
);

const maxQty = computed(() => itemRemaining(currentItem.value));

const isCompatible = computed(() =>
  Boolean(currentItem.value && currentPrinter.value && fitsPrinter(currentItem.value.part_model, currentPrinter.value)),
);

const dialogTitle = computed(() =>
  fixedPrinter.value ? fixedPrinter.value.name : "Запуск печати",
);

function estimatePrintMinutes(partModel, printer, qty) {
  if (!partModel || !printer) return 120;
  const volumeCm3 = (partModel.width_mm * partModel.depth_mm * partModel.height_mm) / 1000;
  const layer = Math.max(0.05, Number(partModel.layer_height_mm) || 0.2);
  const infillFactor = 0.25 + (Number(partModel.infill_percent) || 20) / 100;
  const speedFactor = 200 / Math.max(50, Number(printer.max_speed_mm_s) || 200);
  const perPartMin = (volumeCm3 * infillFactor * (0.2 / layer) * speedFactor) / 1.4;
  return Math.max(15, Math.round((perPartMin * Math.max(1, qty || 1)) / 5) * 5);
}

function pickDefaultItem() {
  const items = availableItems.value;
  if (!items.length) {
    selectedItemId.value = null;
    return;
  }
  const targetPrinter = currentPrinter.value;
  const compatible = targetPrinter
    ? items.find((item) => fitsPrinter(item.part_model, targetPrinter))
    : null;
  selectedItemId.value = (compatible || items[0]).id;
  plannedQty.value = 1;
}

watch(
  () => props.modelValue,
  (open) => {
    if (!open) return;
    error.value = "";
    const defaultOrder =
      eligibleOrders.value.find((order) => order.id === props.initialOrderId) ||
      eligibleOrders.value[0] ||
      null;
    selectedOrderId.value = defaultOrder ? defaultOrder.id : null;
    selectedPrinterId.value = fixedPrinter.value
      ? fixedPrinter.value.id
      : freePrinters.value[0]?.id || null;
    estimatedMin.value = 180;
    pickDefaultItem();
  },
);

watch(selectedOrderId, () => {
  if (!props.modelValue) return;
  if (!availableItems.value.some((item) => item.id === selectedItemId.value)) {
    pickDefaultItem();
  }
});

watch(maxQty, (limit) => {
  if (limit > 0 && plannedQty.value > limit) {
    plannedQty.value = limit;
  }
});

watch(
  [currentItem, currentPrinter, plannedQty],
  ([item, printer, qty]) => {
    if (!props.modelValue || !item || !printer) return;
    estimatedMin.value = estimatePrintMinutes(item.part_model, printer, qty);
  },
);

async function onSubmit() {
  error.value = "";
  if (!currentOrder.value || !currentItem.value) {
    error.value = "Нет доступной позиции для запуска.";
    return;
  }
  if (!currentPrinter.value) {
    error.value = "Нет свободных принтеров.";
    return;
  }
  if (!isCompatible.value) {
    error.value = "Габариты модели превышают рабочую область принтера.";
    return;
  }
  const qty = Number(plannedQty.value);
  const minutes = Number(estimatedMin.value);
  if (!Number.isInteger(qty) || qty < 1 || qty > maxQty.value) {
    error.value = `Можно запланировать от 1 до ${maxQty.value} шт.`;
    return;
  }
  if (!Number.isInteger(minutes) || minutes < 1) {
    error.value = "Укажите ориентировочное время печати в минутах.";
    return;
  }

  submitting.value = true;
  try {
    const job = await ordersApi.startJob(currentOrder.value.id, {
      item_id: currentItem.value.id,
      printer_id: currentPrinter.value.id,
      planned_qty: qty,
      estimated_duration_min: minutes,
    });
    emit("started", {
      orderId: currentOrder.value.id,
      job,
      message: `Запуск на ${currentPrinter.value.name}: ${currentItem.value.part_model.name} (${qty} шт., ≈ ${formatMinutes(minutes)})`,
    });
    emit("update:modelValue", false);
  } catch (err) {
    error.value = extractApiError(err, "Не удалось запустить печать.");
    if (err?.response?.status === 409) {
      emit("conflict");
    }
  } finally {
    submitting.value = false;
  }
}
</script>

<template>
  <StudioDialog
    :model-value="modelValue"
    :title="dialogTitle"
    :max-width="480"
    @update:model-value="emit('update:modelValue', $event)"
  >
    <form class="studio-form" novalidate @submit.prevent="onSubmit">
      <label v-if="fixedPrinter">
        Заказ в работе
        <select v-model.number="selectedOrderId">
          <option v-for="order in eligibleOrders" :key="order.id" :value="order.id">
            №{{ order.id }} ({{ order.client_full_name }})
          </option>
        </select>
      </label>

      <label>
        {{ fixedPrinter ? "Деталь" : `Деталь заказа №${currentOrder?.id ?? ""}` }}
        <select v-model.number="selectedItemId">
          <option v-for="item in availableItems" :key="item.id" :value="item.id">
            {{ item.part_model.name }} ({{ item.material_name }}, остаток {{ itemRemaining(item) }} шт.)
          </option>
        </select>
      </label>

      <label v-if="!fixedPrinter">
        Свободный принтер
        <select v-model.number="selectedPrinterId" :disabled="!freePrinters.length">
          <option v-if="!freePrinters.length" :value="null">Нет свободных принтеров</option>
          <option v-for="printer in freePrinters" :key="printer.id" :value="printer.id">
            {{ printer.name }} ({{ formatDims(printer) }})
          </option>
        </select>
      </label>

      <div v-if="currentItem" class="fit-status" :class="isCompatible ? 'completed' : 'in_progress'" role="status">
        <template v-if="currentPrinter">
          {{ isCompatible ? "✓ Модель помещается" : "Модель не помещается" }}
          <div class="dimensions">
            <span>
              Модель
              <small>{{ formatDims(currentItem.part_model) }}</small>
            </span>
            <span>
              Область печати
              <small>{{ formatDims(currentPrinter) }}</small>
            </span>
          </div>
        </template>
        <template v-else>Дождитесь освобождения принтера</template>
      </div>

      <div class="fields-2">
        <label>
          Количество, шт.
          <input v-model.number="plannedQty" type="number" min="1" :max="maxQty || 1" required />
        </label>
        <label>
          Время, мин
          <input v-model.number="estimatedMin" type="number" min="1" required />
        </label>
      </div>
      <small>Ориентир рассчитывается по габаритам, слою, заполнению и скорости принтера. При необходимости уточните по слайсеру.</small>

      <p v-if="error" class="form-error" role="alert">{{ error }}</p>

      <div class="actions dialog-actions">
        <DitherButton
          type="submit"
          variant="primary"
          icon="play"
          class="full-width"
          :disabled="!isCompatible || !currentItem || !currentPrinter"
          :loading="submitting"
        >
          {{ submitting ? "Запуск..." : "Запустить печать" }}
        </DitherButton>
      </div>
    </form>
  </StudioDialog>
</template>
