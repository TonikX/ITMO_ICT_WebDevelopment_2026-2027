<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref } from "vue";
import DitherBar from "@/components/DitherBar.vue";
import DitherButton from "@/components/DitherButton.vue";
import StatusBadge from "@/components/StatusBadge.vue";
import StudioDialog from "@/components/StudioDialog.vue";
import FinishJobDialog from "@/components/FinishJobDialog.vue";
import { catalogApi } from "@/api/catalog";
import { useAuthStore } from "@/stores/auth";
import { useToastStore } from "@/stores/toast";
import {
  elapsedMinutes,
  extractApiError,
  formatDims,
  formatMinutes,
  formatRemaining,
  jobProgressPercent,
} from "@/utils/format";

const auth = useAuthStore();
const toast = useToastStore();

const activeTab = ref("printers");
const printers = ref([]);
const materials = ref([]);
const loading = ref(true);
const loadError = ref("");
const nowMs = ref(Date.now());

// Printer modal
const printerModalOpen = ref(false);
const editingPrinter = ref(null);
const printerForm = reactive({
  name: "",
  width_mm: 250,
  depth_mm: 210,
  height_mm: 220,
  max_speed_mm_s: 200,
});
const printerError = ref("");
const savingPrinter = ref(false);

// Material modal
const materialModalOpen = ref(false);
const editingMaterial = ref(null);
const materialName = ref("");
const materialError = ref("");
const savingMaterial = ref(false);

// Delete modal (shared for printer or material)
const deleteOpen = ref(false);
const deleteKind = ref(""); // "printer" | "material"
const deleteTarget = ref(null);
const deleteError = ref("");
const deleting = ref(false);

// Finish active print job directly from printer list
const finishOpen = ref(false);
const finishOrderId = ref(null);
const finishJob = ref(null);

let tickTimer = null;
let pollTimer = null;

const busyCount = computed(() => printers.value.filter((p) => p.is_busy).length);

async function loadCatalog(silent = false) {
  if (!silent) {
    loading.value = true;
    loadError.value = "";
  }
  try {
    const [printersData, materialsData] = await Promise.all([
      catalogApi.listPrinters(),
      catalogApi.listMaterials(),
    ]);
    printers.value = printersData;
    materials.value = materialsData;
  } catch (err) {
    if (!silent) {
      loadError.value = extractApiError(err, "Не удалось загрузить справочники.");
    }
  } finally {
    if (!silent) loading.value = false;
  }
}

function openPrinterCreate() {
  editingPrinter.value = null;
  printerForm.name = "";
  printerForm.width_mm = 250;
  printerForm.depth_mm = 210;
  printerForm.height_mm = 220;
  printerForm.max_speed_mm_s = 200;
  printerError.value = "";
  printerModalOpen.value = true;
}

function openPrinterEdit(printer) {
  editingPrinter.value = printer;
  printerForm.name = printer.name;
  printerForm.width_mm = printer.width_mm;
  printerForm.depth_mm = printer.depth_mm;
  printerForm.height_mm = printer.height_mm;
  printerForm.max_speed_mm_s = printer.max_speed_mm_s;
  printerError.value = "";
  printerModalOpen.value = true;
}

async function savePrinter() {
  printerError.value = "";
  const name = printerForm.name.trim();
  const payload = {
    name,
    width_mm: Number(printerForm.width_mm),
    depth_mm: Number(printerForm.depth_mm),
    height_mm: Number(printerForm.height_mm),
    max_speed_mm_s: Number(printerForm.max_speed_mm_s),
  };
  if (!name) {
    printerError.value = "Укажите название принтера.";
    return;
  }
  if (
    !Number.isInteger(payload.width_mm) ||
    payload.width_mm < 1 ||
    !Number.isInteger(payload.depth_mm) ||
    payload.depth_mm < 1 ||
    !Number.isInteger(payload.height_mm) ||
    payload.height_mm < 1 ||
    !Number.isInteger(payload.max_speed_mm_s) ||
    payload.max_speed_mm_s < 1
  ) {
    printerError.value = "Габариты и скорость должны быть целыми положительными числами.";
    return;
  }

  savingPrinter.value = true;
  try {
    if (editingPrinter.value) {
      await catalogApi.updatePrinter(editingPrinter.value.id, payload);
      toast.show(`Принтер «${name}» обновлён`);
    } else {
      await catalogApi.createPrinter(payload);
      toast.show(`Принтер «${name}» добавлен`);
    }
    printerModalOpen.value = false;
    await loadCatalog(true);
  } catch (err) {
    printerError.value = extractApiError(err, "Не удалось сохранить принтер.");
  } finally {
    savingPrinter.value = false;
  }
}

function openMaterialCreate() {
  editingMaterial.value = null;
  materialName.value = "";
  materialError.value = "";
  materialModalOpen.value = true;
}

function openMaterialEdit(material) {
  editingMaterial.value = material;
  materialName.value = material.name;
  materialError.value = "";
  materialModalOpen.value = true;
}

async function saveMaterial() {
  materialError.value = "";
  const name = materialName.value.trim();
  if (!name) {
    materialError.value = "Укажите название материала.";
    return;
  }
  savingMaterial.value = true;
  try {
    if (editingMaterial.value) {
      await catalogApi.updateMaterial(editingMaterial.value.id, { name });
      toast.show(`Материал «${name}» обновлён`);
    } else {
      await catalogApi.createMaterial({ name });
      toast.show(`Материал «${name}» добавлен`);
    }
    materialModalOpen.value = false;
    await loadCatalog(true);
  } catch (err) {
    materialError.value = extractApiError(err, "Не удалось сохранить материал.");
  } finally {
    savingMaterial.value = false;
  }
}

function openDelete(kind, item) {
  deleteKind.value = kind;
  deleteTarget.value = item;
  deleteError.value = "";
  deleteOpen.value = true;
}

async function confirmDelete() {
  if (!deleteTarget.value) return;
  deleteError.value = "";
  deleting.value = true;
  try {
    if (deleteKind.value === "printer") {
      await catalogApi.removePrinter(deleteTarget.value.id);
      toast.show(`Принтер «${deleteTarget.value.name}» удалён`);
    } else {
      await catalogApi.removeMaterial(deleteTarget.value.id);
      toast.show(`Материал «${deleteTarget.value.name}» удалён`);
    }
    deleteOpen.value = false;
    await loadCatalog(true);
  } catch (err) {
    deleteError.value = extractApiError(err, "Не удалось выполнить удаление.");
  } finally {
    deleting.value = false;
  }
}

function openFinishActiveJob(printer) {
  if (!printer.active_job) return;
  finishOrderId.value = printer.active_job.order_id;
  finishJob.value = {
    ...printer.active_job,
    printer_name: printer.name,
  };
  finishOpen.value = true;
}

async function onJobFinished({ message }) {
  toast.show(message);
  await loadCatalog(true);
}

function onVisibilityChange() {
  if (!document.hidden) {
    nowMs.value = Date.now();
    loadCatalog(true);
  }
}

onMounted(() => {
  loadCatalog(false);
  document.addEventListener("visibilitychange", onVisibilityChange);
  tickTimer = setInterval(() => {
    nowMs.value = Date.now();
  }, 5000);
  pollTimer = setInterval(() => {
    if (!document.hidden) loadCatalog(true);
  }, 14000);
});

onBeforeUnmount(() => {
  document.removeEventListener("visibilitychange", onVisibilityChange);
  clearInterval(tickTimer);
  clearInterval(pollTimer);
});
</script>

<template>
  <section class="page-head">
    <div class="line page-head-row">
      <div>
        <div class="date">Справочники оператора</div>
        <h1>Принтеры и материалы</h1>
        <div class="summary-strip">
          <span><b>{{ printers.length }}</b> принтеров</span>
          <span><b>{{ busyCount }}</b> в печати</span>
          <span><b>{{ materials.length }}</b> материалов</span>
        </div>
      </div>

      <DitherButton
        v-if="activeTab === 'printers'"
        variant="primary"
        icon="plus"
        @click="openPrinterCreate"
      >
        Добавить принтер
      </DitherButton>
      <DitherButton v-else variant="primary" icon="plus" @click="openMaterialCreate">
        Добавить материал
      </DitherButton>
    </div>
  </section>

  <section class="page-section">
    <div class="tab-bar catalog-tabs" role="tablist">
      <button
        type="button"
        role="tab"
        :aria-pressed="activeTab === 'printers'"
        @click="activeTab = 'printers'"
      >
        Принтеры ({{ printers.length }})
      </button>
      <button
        type="button"
        role="tab"
        :aria-pressed="activeTab === 'materials'"
        @click="activeTab = 'materials'"
      >
        Материалы ({{ materials.length }})
      </button>
    </div>

    <div v-if="loading" class="loading-inline">Загрузка справочников...</div>

    <div v-else-if="loadError" class="state-box">
      <p class="form-error">{{ loadError }}</p>
      <DitherButton variant="outline" @click="loadCatalog(false)">Повторить</DitherButton>
    </div>

    <!-- Printers tab -->
    <template v-else-if="activeTab === 'printers'">
      <div v-if="!printers.length" class="state-box">
        <h3>Принтеры не добавлены</h3>
        <p>Добавьте 3D-принтеры с габаритами рабочей области и скоростью печати.</p>
      </div>

      <div v-else class="data-table">
        <div class="table-row table-head printers-table-grid">
          <span>Принтер</span>
          <span>Область печати и скорость</span>
          <span>Занятость</span>
          <span>Действия</span>
        </div>

        <div v-for="printer in printers" :key="printer.id" class="table-row printers-table-grid">
          <div>
            <strong>{{ printer.name }}</strong>
            <small>Запусков в истории: {{ printer.jobs_count }}</small>
          </div>

          <div class="mono" data-label="Характеристики">
            <div>{{ formatDims(printer) }}</div>
            <small>до {{ printer.max_speed_mm_s }} мм/с</small>
          </div>

          <div data-label="Занятость">
            <StatusBadge
              :tone="printer.is_busy ? 'in_progress' : 'completed'"
              :label="printer.is_busy ? 'Печатает' : 'Свободен'"
            />
            <template v-if="printer.active_job">
              <div class="catalog-active-job">
                <RouterLink :to="`/operator?order=${printer.active_job.order_id}`" class="jump">
                  <b>№{{ printer.active_job.order_id }}</b>
                  {{ printer.active_job.part_name }} ↗
                </RouterLink>
                <div class="line progress catalog-progress">
                  <span>{{ jobProgressPercent(printer.active_job, nowMs) }}%</span>
                  <DitherBar :percent="jobProgressPercent(printer.active_job, nowMs)" />
                </div>
                <small>
                  Прошло {{ formatMinutes(elapsedMinutes(printer.active_job.started_at, nowMs)) }},
                  {{ formatRemaining(printer.active_job, nowMs) }}
                </small>
              </div>
            </template>
          </div>

          <div class="row-actions">
            <DitherButton
              v-if="printer.active_job && printer.active_job.operator_id === auth.user?.id"
              variant="finish"
              icon="check"
              class="btn-sm"
              @click="openFinishActiveJob(printer)"
            >
              Завершить запуск
            </DitherButton>
            <button type="button" class="outline btn-sm" @click="openPrinterEdit(printer)">
              Изменить
            </button>
            <button
              type="button"
              class="outline danger btn-sm"
              :disabled="printer.jobs_count > 0"
              :title="printer.jobs_count > 0 ? 'На принтере есть зарегистрированные запуски печати' : 'Удалить принтер'"
              @click="openDelete('printer', printer)"
            >
              Удалить
            </button>
          </div>
        </div>
      </div>
    </template>

    <!-- Materials tab -->
    <template v-else>
      <div v-if="!materials.length" class="state-box">
        <h3>Материалы не добавлены</h3>
        <p>Добавьте филаменты (PLA, PETG, ABS, TPU и др.), чтобы клиенты могли выбирать их в заказах.</p>
      </div>

      <div v-else class="data-table">
        <div class="table-row table-head materials-table-grid">
          <span>Материал</span>
          <span>Использование</span>
          <span>Действия</span>
        </div>

        <div v-for="material in materials" :key="material.id" class="table-row materials-table-grid">
          <strong>{{ material.name }}</strong>
          <span data-label="Статус">
            <StatusBadge
              :tone="material.used_in_orders ? 'cancelled' : 'completed'"
              :label="material.used_in_orders ? 'Используется в заказах' : 'Не используется'"
            />
          </span>
          <div class="row-actions">
            <button type="button" class="outline btn-sm" @click="openMaterialEdit(material)">
              Изменить
            </button>
            <button
              type="button"
              class="outline danger btn-sm"
              :disabled="material.used_in_orders"
              :title="material.used_in_orders ? 'Материал используется в позиции заказа' : 'Удалить материал'"
              @click="openDelete('material', material)"
            >
              Удалить
            </button>
          </div>
        </div>
      </div>
    </template>
  </section>

  <!-- Printer create/edit dialog -->
  <StudioDialog
    v-model="printerModalOpen"
    :title="editingPrinter ? 'Редактирование принтера' : 'Новый принтер'"
    :max-width="520"
  >
    <form class="studio-form" novalidate @submit.prevent="savePrinter">
      <label>
        Название принтера *
        <input v-model="printerForm.name" type="text" placeholder="Bambu Lab P1S" required />
      </label>

      <div class="fields-3">
        <label>
          Ширина, мм *
          <input v-model.number="printerForm.width_mm" type="number" min="1" required />
        </label>
        <label>
          Глубина, мм *
          <input v-model.number="printerForm.depth_mm" type="number" min="1" required />
        </label>
        <label>
          Высота, мм *
          <input v-model.number="printerForm.height_mm" type="number" min="1" required />
        </label>
      </div>

      <label>
        Максимальная скорость, мм/с *
        <input v-model.number="printerForm.max_speed_mm_s" type="number" min="1" required />
      </label>

      <p v-if="printerError" class="form-error" role="alert">{{ printerError }}</p>

      <div class="actions dialog-actions">
        <DitherButton type="submit" variant="primary" icon="check" :loading="savingPrinter">
          {{ savingPrinter ? "Сохранение..." : "Сохранить" }}
        </DitherButton>
        <DitherButton type="button" variant="outline" :disabled="savingPrinter" @click="printerModalOpen = false">
          Отмена
        </DitherButton>
      </div>
    </form>
  </StudioDialog>

  <!-- Material create/edit dialog -->
  <StudioDialog
    v-model="materialModalOpen"
    :title="editingMaterial ? 'Редактирование материала' : 'Новый материал'"
    :max-width="460"
  >
    <form class="studio-form" novalidate @submit.prevent="saveMaterial">
      <label>
        Название материала *
        <input v-model="materialName" type="text" placeholder="PETG-CF" required />
      </label>

      <p v-if="materialError" class="form-error" role="alert">{{ materialError }}</p>

      <div class="actions dialog-actions">
        <DitherButton type="submit" variant="primary" icon="check" :loading="savingMaterial">
          {{ savingMaterial ? "Сохранение..." : "Сохранить" }}
        </DitherButton>
        <DitherButton type="button" variant="outline" :disabled="savingMaterial" @click="materialModalOpen = false">
          Отмена
        </DitherButton>
      </div>
    </form>
  </StudioDialog>

  <!-- Delete confirmation dialog -->
  <StudioDialog
    v-model="deleteOpen"
    :title="deleteKind === 'printer' ? 'Удаление принтера' : 'Удаление материала'"
    :max-width="460"
  >
    <div v-if="deleteTarget">
      <p>
        Удалить {{ deleteKind === "printer" ? "принтер" : "материал" }}
        <strong>«{{ deleteTarget.name }}»</strong>?
      </p>
      <p v-if="deleteError" class="form-error" role="alert">{{ deleteError }}</p>
      <div class="actions dialog-actions">
        <DitherButton variant="danger" :loading="deleting" @click="confirmDelete">
          {{ deleting ? "Удаление..." : "Удалить" }}
        </DitherButton>
        <DitherButton variant="outline" :disabled="deleting" @click="deleteOpen = false">
          Отмена
        </DitherButton>
      </div>
    </div>
  </StudioDialog>

  <FinishJobDialog
    v-model="finishOpen"
    :order-id="finishOrderId"
    :job="finishJob"
    @finished="onJobFinished"
    @conflict="loadCatalog(true)"
  />
</template>
