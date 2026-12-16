<script setup>
import { computed, reactive, ref, watch } from "vue";
import StudioDialog from "@/components/StudioDialog.vue";
import DitherButton from "@/components/DitherButton.vue";
import { partModelsApi } from "@/api/partModels";
import { extractApiError } from "@/utils/format";

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false,
  },
  partModel: {
    type: Object,
    default: null,
  },
});

const emit = defineEmits(["update:modelValue", "saved"]);

const form = reactive({
  name: "",
  file_format: "STL",
  file_url: "",
  width_mm: 80,
  depth_mm: 60,
  height_mm: 40,
  layer_height_mm: "0.20",
  infill_percent: 20,
});
const error = ref("");
const submitting = ref(false);

const isEdit = computed(() => Boolean(props.partModel?.id));
const title = computed(() => (isEdit.value ? "Редактирование 3D-модели" : "Новая 3D-модель"));

watch(
  () => [props.modelValue, props.partModel],
  ([open, model]) => {
    if (!open) return;
    error.value = "";
    if (model) {
      form.name = model.name || "";
      form.file_format = model.file_format || "STL";
      form.file_url = model.file_url || "";
      form.width_mm = model.width_mm ?? 80;
      form.depth_mm = model.depth_mm ?? 60;
      form.height_mm = model.height_mm ?? 40;
      form.layer_height_mm = String(model.layer_height_mm ?? "0.20");
      form.infill_percent = model.infill_percent ?? 20;
    } else {
      form.name = "";
      form.file_format = "STL";
      form.file_url = "";
      form.width_mm = 80;
      form.depth_mm = 60;
      form.height_mm = 40;
      form.layer_height_mm = "0.20";
      form.infill_percent = 20;
    }
  },
  { immediate: true },
);

async function onSubmit() {
  error.value = "";
  const name = form.name.trim();
  const fileUrl = form.file_url.trim();
  const width = Number(form.width_mm);
  const depth = Number(form.depth_mm);
  const height = Number(form.height_mm);
  const layer = Number(String(form.layer_height_mm).replace(",", "."));
  const infill = Number(form.infill_percent);

  if (!name || !fileUrl) {
    error.value = "Укажите название модели и ссылку на файл.";
    return;
  }
  if (!Number.isInteger(width) || width < 1 || !Number.isInteger(depth) || depth < 1 || !Number.isInteger(height) || height < 1) {
    error.value = "Габариты должны быть целыми положительными числами (мм).";
    return;
  }
  if (Number.isNaN(layer) || layer < 0.01 || layer > 1) {
    error.value = "Толщина слоя должна быть от 0.01 до 1.00 мм.";
    return;
  }
  if (!Number.isInteger(infill) || infill < 0 || infill > 100) {
    error.value = "Заполнение должно быть целым числом от 0 до 100%.";
    return;
  }

  const payload = {
    name,
    file_format: form.file_format,
    file_url: fileUrl,
    width_mm: width,
    depth_mm: depth,
    height_mm: height,
    layer_height_mm: layer.toFixed(2),
    infill_percent: infill,
  };

  submitting.value = true;
  try {
    const saved = isEdit.value
      ? await partModelsApi.update(props.partModel.id, payload)
      : await partModelsApi.create(payload);
    emit("saved", saved);
    emit("update:modelValue", false);
  } catch (err) {
    error.value = extractApiError(err, "Не удалось сохранить 3D-модель.");
  } finally {
    submitting.value = false;
  }
}
</script>

<template>
  <StudioDialog
    :model-value="modelValue"
    :title="title"
    :max-width="560"
    @update:model-value="emit('update:modelValue', $event)"
  >
    <form class="studio-form" novalidate @submit.prevent="onSubmit">
      <div class="fields-2">
        <label>
          Название *
          <input v-model="form.name" type="text" placeholder="Корпус датчика" required />
        </label>
        <label>
          Формат файла *
          <select v-model="form.file_format">
            <option value="STL">STL</option>
            <option value="OBJ">OBJ</option>
            <option value="3MF">3MF</option>
          </select>
        </label>
      </div>

      <label>
        Ссылка на файл модели *
        <input
          v-model="form.file_url"
          type="text"
          placeholder="https://files.example.com/sensor_case.stl"
          required
        />
      </label>

      <div class="fields-3">
        <label>
          Ширина, мм *
          <input v-model.number="form.width_mm" type="number" min="1" required />
        </label>
        <label>
          Глубина, мм *
          <input v-model.number="form.depth_mm" type="number" min="1" required />
        </label>
        <label>
          Высота, мм *
          <input v-model.number="form.height_mm" type="number" min="1" required />
        </label>
      </div>

      <div class="fields-2">
        <label>
          Толщина слоя, мм *
          <input
            v-model="form.layer_height_mm"
            type="number"
            min="0.01"
            max="1.00"
            step="0.01"
            required
          />
        </label>
        <label>
          Заполнение, % *
          <input v-model.number="form.infill_percent" type="number" min="0" max="100" required />
        </label>
      </div>

      <p v-if="error" class="form-error" role="alert">{{ error }}</p>

      <div class="actions dialog-actions">
        <DitherButton type="submit" variant="primary" icon="check" :loading="submitting">
          {{ submitting ? "Сохранение..." : isEdit ? "Сохранить изменения" : "Создать модель" }}
        </DitherButton>
        <DitherButton
          type="button"
          variant="outline"
          :disabled="submitting"
          @click="emit('update:modelValue', false)"
        >
          Отмена
        </DitherButton>
      </div>
    </form>
  </StudioDialog>
</template>
