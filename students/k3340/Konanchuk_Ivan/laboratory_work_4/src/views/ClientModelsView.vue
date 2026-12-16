<script setup>
import { computed, onMounted, ref } from "vue";
import DitherButton from "@/components/DitherButton.vue";
import StatusBadge from "@/components/StatusBadge.vue";
import StudioDialog from "@/components/StudioDialog.vue";
import PartModelDialog from "@/components/PartModelDialog.vue";
import { partModelsApi } from "@/api/partModels";
import { useToastStore } from "@/stores/toast";
import { extractApiError, formatDims } from "@/utils/format";

const toast = useToastStore();

const formatTabs = [
  { id: "ALL", label: "Все" },
  { id: "STL", label: "STL" },
  { id: "OBJ", label: "OBJ" },
  { id: "3MF", label: "3MF" },
];

const models = ref([]);
const loading = ref(true);
const loadError = ref("");
const searchQuery = ref("");
const formatFilter = ref("ALL");

const editorOpen = ref(false);
const editingModel = ref(null);

const detailOpen = ref(false);
const inspectedModel = ref(null);

const deleteOpen = ref(false);
const deletingModel = ref(null);
const deleting = ref(false);
const deleteError = ref("");

const filteredModels = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  return models.value.filter((model) => {
    if (formatFilter.value !== "ALL" && model.file_format !== formatFilter.value) return false;
    if (q) {
      const hay = `${model.name} ${model.file_format} ${model.file_url}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
});

async function loadModels() {
  loading.value = true;
  loadError.value = "";
  try {
    models.value = await partModelsApi.list();
  } catch (err) {
    loadError.value = extractApiError(err, "Не удалось загрузить список 3D-моделей.");
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  editingModel.value = null;
  editorOpen.value = true;
}

function openInspect(model) {
  inspectedModel.value = model;
  detailOpen.value = true;
}

function openEdit(model) {
  detailOpen.value = false;
  editingModel.value = model;
  editorOpen.value = true;
}

function openDelete(model) {
  detailOpen.value = false;
  deletingModel.value = model;
  deleteError.value = "";
  deleteOpen.value = true;
}

function onSaved(saved) {
  const idx = models.value.findIndex((item) => item.id === saved.id);
  if (idx >= 0) {
    models.value[idx] = saved;
    toast.show(`Модель «${saved.name}» обновлена`);
  } else {
    models.value.push(saved);
    toast.show(`Модель «${saved.name}» добавлена`);
  }
}

async function confirmDelete() {
  if (!deletingModel.value) return;
  deleteError.value = "";
  deleting.value = true;
  try {
    await partModelsApi.remove(deletingModel.value.id);
    const removedName = deletingModel.value.name;
    models.value = models.value.filter((item) => item.id !== deletingModel.value.id);
    deleteOpen.value = false;
    toast.show(`Модель «${removedName}» удалена`);
  } catch (err) {
    deleteError.value = extractApiError(err, "Не удалось удалить модель.");
  } finally {
    deleting.value = false;
  }
}

function resetFilters() {
  searchQuery.value = "";
  formatFilter.value = "ALL";
}

onMounted(loadModels);
</script>

<template>
  <section class="page-head">
    <div class="line page-head-row">
      <div>
        <div class="date">Каталог клиента</div>
        <h1>Мои 3D-модели</h1>
        <p>Храните параметры деталей для повторного использования в заказах. Модели из оформленных заказов доступны только для просмотра.</p>
      </div>
      <DitherButton variant="primary" icon="plus" @click="openCreate">
        Новая 3D-модель
      </DitherButton>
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
          aria-label="Поиск по названию или ссылке на файл"
          placeholder="Поиск по названию или файлу"
        />
      </label>

      <div class="tab-bar" role="group" aria-label="Фильтр формата">
        <button
          v-for="tab in formatTabs"
          :key="tab.id"
          type="button"
          :aria-pressed="formatFilter === tab.id"
          @click="formatFilter = tab.id"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>

    <div v-if="loading" class="loading-inline">Загрузка 3D-моделей...</div>

    <div v-else-if="loadError" class="state-box">
      <p class="form-error">{{ loadError }}</p>
      <DitherButton variant="outline" @click="loadModels">Повторить</DitherButton>
    </div>

    <div v-else-if="!models.length" class="state-box">
      <h3>У вас пока нет 3D-моделей</h3>
      <p>Добавьте первую модель с габаритами, слоем и заполнением, после этого её можно выбрать при оформлении заказа.</p>
      <div class="actions form-actions-left">
        <DitherButton variant="primary" icon="plus" @click="openCreate">Добавить 3D-модель</DitherButton>
      </div>
    </div>

    <div v-else-if="!filteredModels.length" class="state-box">
      <p>По текущему фильтру модели не найдены.</p>
      <DitherButton variant="outline" @click="resetFilters">Сбросить фильтры</DitherButton>
    </div>

    <div v-else class="data-table models-table">
      <div class="table-row table-head models-grid">
        <span>Модель</span>
        <span>Габариты</span>
        <span>Слой / Заполнение</span>
        <span>Статус</span>
        <span>Действия</span>
      </div>

      <div v-for="model in filteredModels" :key="model.id" class="table-row models-grid">
        <div>
          <button type="button" class="row-title-btn" @click="openInspect(model)">
            <strong>{{ model.name }}</strong>
          </button>
          <small>
            <span class="format">{{ model.file_format }}</span>
            <span class="url-preview">{{ model.file_url }}</span>
          </small>
        </div>

        <span class="mono" data-label="Габариты">{{ formatDims(model) }}</span>

        <span class="mono" data-label="Параметры">
          {{ String(model.layer_height_mm).replace(".", ",") }} мм / {{ model.infill_percent }}%
        </span>

        <span data-label="Статус">
          <StatusBadge
            :tone="model.used_in_orders ? 'cancelled' : 'completed'"
            :label="model.used_in_orders ? 'В заказах' : 'Свободна'"
          />
        </span>

        <div class="row-actions">
          <button type="button" class="outline btn-sm" @click="openInspect(model)">
            Подробнее
          </button>
          <button
            type="button"
            class="outline btn-sm"
            :disabled="model.used_in_orders"
            :title="model.used_in_orders ? 'Модель используется в заказе и заблокирована для изменений' : 'Редактировать'"
            @click="openEdit(model)"
          >
            Изменить
          </button>
          <button
            type="button"
            class="outline danger btn-sm"
            :disabled="model.used_in_orders"
            :title="model.used_in_orders ? 'Модель используется в заказе и не может быть удалена' : 'Удалить'"
            @click="openDelete(model)"
          >
            Удалить
          </button>
        </div>
      </div>
    </div>
  </section>

  <!-- Full read-only inspection dialog (works for both unlocked and locked models) -->
  <StudioDialog v-model="detailOpen" :title="inspectedModel?.name || 'Характеристики 3D-модели'" :max-width="540">
    <div v-if="inspectedModel" class="spec-sheet">
      <div class="spec-row">
        <span>Формат файла</span>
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
        <span>Габариты (Ш × Г × В)</span>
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
      <div class="spec-row">
        <span>Использование</span>
        <StatusBadge
          :tone="inspectedModel.used_in_orders ? 'cancelled' : 'completed'"
          :label="inspectedModel.used_in_orders ? 'Используется в заказах' : 'Не используется в заказах'"
        />
      </div>

      <p v-if="inspectedModel.used_in_orders" class="spec-note">
        Эта 3D-модель уже включена в заказ, поэтому её редактирование и удаление заблокированы для сохранения истории печати.
      </p>

      <div class="actions dialog-actions">
        <template v-if="!inspectedModel.used_in_orders">
          <DitherButton variant="finish" @click="openEdit(inspectedModel)">Изменить</DitherButton>
          <DitherButton variant="danger" @click="openDelete(inspectedModel)">Удалить</DitherButton>
        </template>
        <DitherButton variant="outline" @click="detailOpen = false">Закрыть</DitherButton>
      </div>
    </div>
  </StudioDialog>

  <PartModelDialog v-model="editorOpen" :part-model="editingModel" @saved="onSaved" />

  <StudioDialog v-model="deleteOpen" title="Удаление 3D-модели" :max-width="460">
    <div v-if="deletingModel">
      <p>
        Удалить 3D-модель <strong>«{{ deletingModel.name }}»</strong>? Это действие нельзя отменить.
      </p>
      <p v-if="deleteError" class="form-error" role="alert">{{ deleteError }}</p>
      <div class="actions dialog-actions">
        <DitherButton variant="danger" :loading="deleting" @click="confirmDelete">
          {{ deleting ? "Удаление..." : "Удалить модель" }}
        </DitherButton>
        <DitherButton variant="outline" :disabled="deleting" @click="deleteOpen = false">
          Отмена
        </DitherButton>
      </div>
    </div>
  </StudioDialog>
</template>
