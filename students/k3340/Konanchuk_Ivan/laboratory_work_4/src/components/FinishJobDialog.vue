<script setup>
import { ref, watch } from "vue";
import StudioDialog from "@/components/StudioDialog.vue";
import DitherButton from "@/components/DitherButton.vue";
import { ordersApi } from "@/api/orders";
import { extractApiError } from "@/utils/format";

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false,
  },
  orderId: {
    type: Number,
    default: null,
  },
  job: {
    type: Object,
    default: null,
  },
});

const emit = defineEmits(["update:modelValue", "finished", "conflict"]);

const printedQty = ref(0);
const error = ref("");
const submittingMode = ref("");

watch(
  () => [props.modelValue, props.job],
  ([open, job]) => {
    if (open && job) {
      printedQty.value = job.planned_qty ?? 0;
      error.value = "";
      submittingMode.value = "";
    }
  },
  { immediate: true },
);

async function submit(mode) {
  error.value = "";
  if (!props.orderId || !props.job) return;
  const qty = Number(printedQty.value);
  if (!Number.isInteger(qty) || qty < 0 || qty > props.job.planned_qty) {
    error.value = `Число годных деталей должно быть от 0 до ${props.job.planned_qty}.`;
    return;
  }
  submittingMode.value = mode;
  try {
    const updated = await ordersApi.finishJob(props.orderId, props.job.id, {
      status: mode,
      printed_qty: qty,
    });
    const verb = mode === "cancelled" ? "отменён" : "завершён";
    const printerLabel = props.job.printer_name ? ` ${props.job.printer_name} свободен` : "";
    emit("finished", {
      orderId: props.orderId,
      job: updated,
      message: `Запуск №${props.job.id} ${verb}. Годных: ${qty} шт.${printerLabel}`,
    });
    emit("update:modelValue", false);
  } catch (err) {
    error.value = extractApiError(err, "Не удалось обновить статус запуска.");
    if (err?.response?.status === 409) {
      emit("conflict");
    }
  } finally {
    submittingMode.value = "";
  }
}
</script>

<template>
  <StudioDialog
    :model-value="modelValue"
    title="Итог печати"
    :max-width="480"
    @update:model-value="emit('update:modelValue', $event)"
  >
    <form v-if="job" class="studio-form" novalidate @submit.prevent="submit('completed')">
      <p>
        {{ job.part_name }}
        <template v-if="job.printer_name">на {{ job.printer_name }}</template>
      </p>

      <label>
        Годных деталей из {{ job.planned_qty }}
        <input
          v-model.number="printedQty"
          type="number"
          min="0"
          :max="job.planned_qty"
          required
        />
      </label>

      <p>При полном браке укажите 0. При отмене запуска годные детали тоже пойдут в зачёт.</p>

      <p v-if="error" class="form-error" role="alert">{{ error }}</p>

      <div class="actions dialog-actions">
        <DitherButton
          type="submit"
          variant="finish"
          icon="check"
          :disabled="Boolean(submittingMode)"
          :loading="submittingMode === 'completed'"
        >
          {{ submittingMode === "completed" ? "Сохранение..." : "Завершить запуск" }}
        </DitherButton>
        <DitherButton
          type="button"
          variant="outline"
          :disabled="Boolean(submittingMode)"
          :loading="submittingMode === 'cancelled'"
          @click="submit('cancelled')"
        >
          {{ submittingMode === "cancelled" ? "Отмена..." : "Отменить запуск" }}
        </DitherButton>
      </div>
    </form>
  </StudioDialog>
</template>
