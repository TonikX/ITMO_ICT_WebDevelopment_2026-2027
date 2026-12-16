<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import DitherButton from "@/components/DitherButton.vue";
import PartModelDialog from "@/components/PartModelDialog.vue";
import { catalogApi } from "@/api/catalog";
import { ordersApi } from "@/api/orders";
import { partModelsApi } from "@/api/partModels";
import { useToastStore } from "@/stores/toast";
import { extractApiError, formatDims } from "@/utils/format";

const route = useRoute();
const router = useRouter();
const toast = useToastStore();

const orderId = computed(() => (route.params.id ? Number(route.params.id) : null));
const isEdit = computed(() => Boolean(orderId.value));

const partModels = ref([]);
const materials = ref([]);
const rows = ref([]);

const loading = ref(true);
const loadError = ref("");
const submitError = ref("");
const submitting = ref(false);

const modelDialogOpen = ref(false);
const pendingRowKey = ref(null);

let nextRowKey = 1;

function createEmptyRow(modelId = null, materialId = null, quantity = 1) {
  return {
    key: nextRowKey++,
    part_model_id: modelId ?? partModels.value[0]?.id ?? null,
    material_id: materialId ?? materials.value[0]?.id ?? null,
    quantity,
  };
}

const partModelMap = computed(() => {
  const map = new Map();
  for (const model of partModels.value) map.set(model.id, model);
  return map;
});

const materialMap = computed(() => {
  const map = new Map();
  for (const material of materials.value) map.set(material.id, material);
  return map;
});

const totalQuantity = computed(() =>
  rows.value.reduce((sum, row) => sum + (Number(row.quantity) > 0 ? Number(row.quantity) : 0), 0),
);

const uniqueMaterials = computed(() => {
  const seen = new Set();
  const list = [];
  for (const row of rows.value) {
    const mat = materialMap.value.get(row.material_id);
    if (mat && !seen.has(mat.id)) {
      seen.add(mat.id);
      list.push(mat.name);
    }
  }
  return list;
});

const canSubmit = computed(
  () =>
    rows.value.length > 0 &&
    partModels.value.length > 0 &&
    materials.value.length > 0 &&
    rows.value.every(
      (row) => row.part_model_id && row.material_id && Number.isInteger(Number(row.quantity)) && Number(row.quantity) > 0,
    ),
);

function addRow() {
  rows.value.push(createEmptyRow());
}

function removeRow(key) {
  if (rows.value.length <= 1) return;
  rows.value = rows.value.filter((row) => row.key !== key);
}

function openQuickModelCreate(rowKey = null) {
  pendingRowKey.value = rowKey;
  modelDialogOpen.value = true;
}

function onModelCreated(created) {
  partModels.value.push(created);
  toast.show(`Модель «${created.name}» создана и выбрана`);

  if (!rows.value.length) {
    rows.value.push(createEmptyRow(created.id, materials.value[0]?.id ?? null, 1));
    return;
  }

  if (pendingRowKey.value !== null) {
    const target = rows.value.find((row) => row.key === pendingRowKey.value);
    if (target) {
      target.part_model_id = created.id;
      return;
    }
  }

  const emptyRow = rows.value.find((row) => !row.part_model_id);
  if (emptyRow) {
    emptyRow.part_model_id = created.id;
  } else {
    rows.value.push(createEmptyRow(created.id, materials.value[0]?.id ?? null, 1));
  }
}

async function loadData() {
  loading.value = true;
  loadError.value = "";
  try {
    const requests = [partModelsApi.list(), catalogApi.listMaterials()];
    if (isEdit.value) {
      requests.push(ordersApi.get(orderId.value));
    }
    const [modelsData, materialsData, existingOrder] = await Promise.all(requests);
    partModels.value = modelsData;
    materials.value = materialsData;

    if (isEdit.value) {
      const hasJobs = (existingOrder.items || []).some((item) => (item.jobs || []).length > 0);
      if (existingOrder.status !== "new" || hasJobs) {
        toast.show("Редактировать можно только новый заказ без запусков печати.");
        await router.replace(`/orders/${orderId.value}`);
        return;
      }
      rows.value = (existingOrder.items || []).map((item) =>
        createEmptyRow(item.part_model.id, item.material_id, item.quantity),
      );
      if (!rows.value.length) {
        rows.value = [createEmptyRow()];
      }
    } else {
      rows.value = [createEmptyRow()];
    }
  } catch (err) {
    if (err?.response?.status === 404 || err?.response?.status === 403) {
      toast.show(extractApiError(err, "Заказ недоступен для редактирования."));
      await router.replace("/orders");
      return;
    }
    loadError.value = extractApiError(err, "Не удалось загрузить данные для оформления заказа.");
  } finally {
    loading.value = false;
  }
}

async function onSubmit() {
  submitError.value = "";
  if (!canSubmit.value) {
    submitError.value = "Выберите 3D-модель, материал и укажите количество больше 0 для каждой позиции.";
    return;
  }
  const itemsPayload = rows.value.map((row) => ({
    part_model_id: Number(row.part_model_id),
    material_id: Number(row.material_id),
    quantity: Number(row.quantity),
  }));

  submitting.value = true;
  try {
    if (isEdit.value) {
      await ordersApi.update(orderId.value, itemsPayload);
      toast.show(`Заказ №${orderId.value} обновлён`);
      await router.push(`/orders/${orderId.value}`);
    } else {
      const created = await ordersApi.create(itemsPayload);
      toast.show(`Заказ №${created.id} оформлен`);
      await router.push(`/orders/${created.id}`);
    }
  } catch (err) {
    submitError.value = extractApiError(err, "Не удалось сохранить заказ.");
  } finally {
    submitting.value = false;
  }
}

onMounted(loadData);
</script>

<template>
  <section class="page-head">
    <div class="line page-head-row">
      <div>
        <RouterLink :to="isEdit ? `/orders/${orderId}` : '/orders'" class="crumb-link">
          ← {{ isEdit ? `К заказу №${orderId}` : "К списку заказов" }}
        </RouterLink>
        <h1>{{ isEdit ? `Редактирование заказа №${orderId}` : "Новый заказ" }}</h1>
        <p>Выберите 3D-модели, материал и количество деталей. Повторять модель или материал в разных позициях можно.</p>
      </div>
      <DitherButton variant="assign" icon="plus" @click="openQuickModelCreate(null)">
        Новая 3D-модель
      </DitherButton>
    </div>
  </section>

  <section class="page-section">
    <div v-if="loading" class="loading-inline">Подготовка формы заказа...</div>

    <div v-else-if="loadError" class="state-box">
      <p class="form-error">{{ loadError }}</p>
      <DitherButton variant="outline" @click="loadData">Повторить</DitherButton>
    </div>

    <div v-else-if="!materials.length" class="state-box">
      <h3>Справочник материалов пуст</h3>
      <p>Обратитесь к оператору, чтобы добавить доступные материалы для 3D-печати.</p>
    </div>

    <form v-else class="split-2 studio-form" novalidate @submit.prevent="onSubmit">
      <div>
        <div class="line">
          <h2>Позиции заказа <sup>{{ rows.length }}</sup></h2>
          <DitherButton
            v-if="partModels.length"
            type="button"
            variant="outline"
            icon="plus"
            @click="addRow"
          >
            Добавить позицию
          </DitherButton>
        </div>

        <div v-if="!partModels.length" class="state-box">
          <h3>Сначала добавьте 3D-модель</h3>
          <p>У вас пока нет сохранённых 3D-моделей. Создайте первую модель прямо здесь, и она автоматически подставится в заказ.</p>
          <div class="actions form-actions-left">
            <DitherButton type="button" variant="primary" icon="plus" @click="openQuickModelCreate(rows[0]?.key ?? null)">
              Создать первую 3D-модель
            </DitherButton>
          </div>
        </div>

        <div v-else class="order-rows">
          <div v-for="(row, index) in rows" :key="row.key" class="order-item-row">
            <div class="line order-row-head">
              <strong>Позиция {{ index + 1 }}</strong>
              <div class="row-actions">
                <button
                  type="button"
                  class="text-link"
                  @click="openQuickModelCreate(row.key)"
                >
                  + Новая модель
                </button>
                <button
                  v-if="rows.length > 1"
                  type="button"
                  class="text-link danger-text"
                  @click="removeRow(row.key)"
                >
                  Удалить
                </button>
              </div>
            </div>

            <div class="order-row-fields">
              <label>
                3D-модель *
                <select v-model.number="row.part_model_id" required>
                  <option :value="null" disabled>Выберите модель</option>
                  <option v-for="model in partModels" :key="model.id" :value="model.id">
                    {{ model.name }} ({{ model.file_format }}, {{ formatDims(model) }})
                  </option>
                </select>
              </label>

              <label>
                Материал *
                <select v-model.number="row.material_id" required>
                  <option :value="null" disabled>Выберите материал</option>
                  <option v-for="material in materials" :key="material.id" :value="material.id">
                    {{ material.name }}
                  </option>
                </select>
              </label>

              <label>
                Количество *
                <input v-model.number="row.quantity" type="number" min="1" required />
              </label>
            </div>

            <small v-if="partModelMap.get(row.part_model_id)" class="order-row-spec">
              <span class="format">{{ partModelMap.get(row.part_model_id).file_format }}</span>
              {{ formatDims(partModelMap.get(row.part_model_id)) }}
              , слой {{ String(partModelMap.get(row.part_model_id).layer_height_mm).replace(".", ",") }} мм,
              заполнение {{ partModelMap.get(row.part_model_id).infill_percent }}%
            </small>
          </div>
        </div>
      </div>

      <aside class="aside-column sticky-summary">
        <h2>Сводка заказа</h2>

        <div class="summary-kpis">
          <div class="kpi-row">
            <span>Позиций</span>
            <b class="mono">{{ rows.length }}</b>
          </div>
          <div class="kpi-row">
            <span>Всего деталей</span>
            <b class="mono">{{ totalQuantity }} шт.</b>
          </div>
          <div class="kpi-row">
            <span>Материалы</span>
            <b class="mono">{{ uniqueMaterials.length ? uniqueMaterials.join(", ") : "-" }}</b>
          </div>
        </div>

        <div v-if="partModels.length" class="summary-items">
          <div v-for="(row, idx) in rows" :key="row.key" class="line summary-item-line">
            <span>
              {{ partModelMap.get(row.part_model_id)?.name || `Позиция ${idx + 1}` }}
              <small>{{ materialMap.get(row.material_id)?.name || "-" }}</small>
            </span>
            <strong class="mono">{{ row.quantity || 0 }} шт.</strong>
          </div>
        </div>

        <p v-if="submitError" class="form-error" role="alert">{{ submitError }}</p>

        <div class="actions summary-actions">
          <DitherButton
            type="submit"
            variant="primary"
            icon="check"
            class="full-width"
            :disabled="!canSubmit"
            :loading="submitting"
          >
            {{
              submitting
                ? "Сохранение..."
                : isEdit
                  ? "Сохранить изменения"
                  : "Оформить заказ"
            }}
          </DitherButton>
          <RouterLink :to="isEdit ? `/orders/${orderId}` : '/orders'" class="outline full-width">
            Отмена
          </RouterLink>
        </div>
      </aside>
    </form>
  </section>

  <PartModelDialog v-model="modelDialogOpen" :part-model="null" @saved="onModelCreated" />
</template>
